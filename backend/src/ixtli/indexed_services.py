"""Reported services only. A port, version or index does not prove vulnerability."""
from collections import defaultdict
from .passive_contracts import ServiceView, ServicesDataset, ServicesDetails, aggregate, seconds, validate_snapshot

REVIEW = {'telnet', 'rdp'}

class IndexedServicesAdapter:
    def evaluate(self, dataset: ServicesDataset, authorized_asset: str, as_of: str):
        from .adapters import Result
        cutoff = validate_snapshot(dataset, authorized_asset, as_of)
        rows = [r for r in dataset.observations if r.asset == authorized_asset]
        groups = defaultdict(list)
        for row in rows:
            groups[row.transport, row.port].append(row)
        views = []
        for group in groups.values():
            latest = max(seconds(r.observed_at) for r in group)
            current = [r for r in group if seconds(r.observed_at) == latest]
            conflict = len({(r.service, r.product, r.version) for r in current}) > 1
            for row in sorted({r.model_dump_json(): r for r in group}.values(), key=lambda r: (r.observed_at, r.source_record_id)):
                if seconds(row.observed_at) != latest or cutoff - seconds(row.observed_at) > 30*86400:
                    status, reason = 'UNKNOWN', 'STALE'
                elif conflict:
                    status, reason = 'UNKNOWN', 'CONFLICT'
                elif dataset.coverage != 'COMPLETE':
                    status, reason = 'UNKNOWN', 'INCOMPLETE'
                elif row.service == 'unknown':
                    status, reason = 'UNKNOWN', 'UNSUPPORTED'
                elif row.service in REVIEW:
                    status, reason = 'FOUND', 'SERVICE_REVIEW'
                else:
                    status, reason = 'NO_SIGNAL', 'NO_INDEXED_SIGNAL'
                views.append(ServiceView(**{k: v for k, v in row.model_dump().items() if k != 'asset'}, status=status, reason=reason))
        # Past observations remain visible but do not invalidate an unambiguous latest snapshot.
        latest_views = [v for v in views if seconds(v.observed_at) == max(seconds(r.observed_at) for r in groups[v.transport, v.port])]
        statuses = [v.status for v in latest_views]
        status, reason = aggregate(statuses or ['NO_SIGNAL'], dataset.coverage == 'COMPLETE')
        return Result(capability='indexed_services', status=status, reason=reason,
                      matched_assets=[authorized_asset] if rows else [], rejected_out_of_scope=len(dataset.observations)-len(rows),
                      observation_count=len(rows), observation_dates=sorted({r.observed_at for r in rows}),
                      details=ServicesDetails(coverage=dataset.coverage, services=views), envelope_version=1,
                      policy_version='passive-snapshot-v1')
