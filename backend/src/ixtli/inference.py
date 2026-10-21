"""Closed inference protocol. Proposals are data, never execution authority."""
import hashlib
import json
import os
from typing import Literal

from pydantic import BaseModel, ConfigDict, Field

from .catalog import CATALOG

VERSION = 'scripted-context-v1'
INPUT_LIMIT = 1536
OUTPUT_LIMIT = 512
TOKEN_RESERVATION = INPUT_LIMIT + OUTPUT_LIMIT
PRICE_MICRO_USD = 2  # Deliberately simulated tariff, NOT an AWS price.
COST_RESERVATION = TOKEN_RESERVATION * PRICE_MICRO_USD

Operation = Literal['asset_discovery', 'certificate_evidence', 'email_posture',
                    'indexed_services', 'identity_exposure', 'repository_signals']
Reason = Literal['COVERAGE_REMAINING', 'CONFLICTING_SIGNALS', 'INSUFFICIENT_DATA', 'COVERAGE_COMPLETE']


class Closed(BaseModel):
    model_config = ConfigDict(extra='forbid', strict=True, frozen=True)


class Observation(Closed):
    reference: str = Field(pattern=r'^step:[0-3]$')
    operation: Operation
    status: Literal['FOUND', 'NO_SIGNAL', 'UNKNOWN']


class Context(Closed):
    asset: str
    plan: list[Operation] = Field(min_length=1, max_length=4)
    observations: list[Observation] = Field(min_length=1, max_length=4)


class Proposal(Closed):
    asset: str
    action: Literal['continue', 'finalize']
    next_operation: Operation | None
    reason: Reason
    references: list[str] = Field(min_length=1, max_length=4)


class Usage(Closed):
    input_tokens: int = Field(ge=0, le=INPUT_LIMIT)
    output_tokens: int = Field(ge=0, le=OUTPUT_LIMIT)
    cost_micro_usd: int = Field(ge=0, le=COST_RESERVATION)


class Response(Closed):
    proposal: Proposal
    usage: Usage


def canonical(value):
    return json.dumps(value, sort_keys=True, separators=(',', ':'), ensure_ascii=True)


def checked_context(value):
    context = Context.model_validate(value)
    expected = [op for op, entry in CATALOG.items() if context.asset in entry['assets']]
    if context.plan != expected or not expected or len(context.observations) > len(expected):
        raise ValueError('INFERENCE_CONTEXT')
    for ordinal, observation in enumerate(context.observations):
        if observation.reference != f'step:{ordinal}' or observation.operation != expected[ordinal]:
            raise ValueError('INFERENCE_CONTEXT')
    if len(canonical(context.model_dump()).encode()) > INPUT_LIMIT:
        raise ValueError('INFERENCE_CONTEXT')
    return context


def digest(context):
    return hashlib.sha256(canonical(checked_context(context).model_dump()).encode()).hexdigest()


def expected_reason(context):
    statuses = {observation.status for observation in context.observations}
    if 'FOUND' in statuses and 'NO_SIGNAL' in statuses:
        return 'CONFLICTING_SIGNALS'  # Different observations, not a diagnosis.
    if 'UNKNOWN' in statuses:
        return 'INSUFFICIENT_DATA'
    return 'COVERAGE_COMPLETE' if len(context.observations) == len(context.plan) else 'COVERAGE_REMAINING'


def validate_response(value, context):
    context = checked_context(context)
    response = Response.model_validate(value)
    proposal, usage = response.proposal, response.usage
    complete = len(context.observations) == len(context.plan)
    expected = None if complete else context.plan[len(context.observations)]
    if (proposal.asset != context.asset or proposal.next_operation != expected
            or proposal.action != ('finalize' if complete else 'continue')
            or proposal.reason != expected_reason(context)
            or proposal.references != [o.reference for o in context.observations]
            or usage.cost_micro_usd != (usage.input_tokens + usage.output_tokens) * PRICE_MICRO_USD):
        raise ValueError('INFERENCE_PROPOSAL')
    return response.model_dump()


class ScriptedProvider:
    """Deterministic simulation driven by observed coverage and status metadata."""
    def infer(self, value):
        context = checked_context(value)
        complete = len(context.observations) == len(context.plan)
        proposal = {'asset': context.asset, 'action': 'finalize' if complete else 'continue',
            'next_operation': None if complete else context.plan[len(context.observations)],
            'reason': expected_reason(context), 'references': [o.reference for o in context.observations]}
        # Simulation units measured in serialized bytes. No claim about model tokenizers.
        used_in, used_out = len(canonical(context.model_dump()).encode()), len(canonical(proposal).encode())
        return validate_response({'proposal': proposal, 'usage': {'input_tokens': used_in,
            'output_tokens': used_out, 'cost_micro_usd': (used_in + used_out) * PRICE_MICRO_USD}}, value)


def provider():
    # Neither credentials nor an environment typo can instantiate an AWS client.
    if os.environ.get('IXTLI_INFERENCE_PROVIDER', 'scripted') != 'scripted':
        raise ValueError('INFERENCE_DISABLED')
    return ScriptedProvider()


def migrate(db):
    db.execute('''CREATE TABLE inference_decisions(
        run_id TEXT NOT NULL, ordinal INTEGER NOT NULL CHECK(ordinal>=0),
        context_digest TEXT NOT NULL, response TEXT NOT NULL,
        reservation_key TEXT NOT NULL, claim_attempt INTEGER NOT NULL,
        PRIMARY KEY(run_id,ordinal),
        FOREIGN KEY(run_id,reservation_key) REFERENCES workflow_reservations(run_id,reservation_key))''')
    db.execute('INSERT INTO migrations VALUES(6)')
