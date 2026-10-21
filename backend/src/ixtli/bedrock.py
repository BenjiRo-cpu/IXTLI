"""Converse protocol seam, exercised with injected stubs only in this release.

No SDK dependency, client factory, credentials lookup or runtime activation path.
Actual AWS use requires a later reviewed transport, tariff and network decision.
"""
import json
from time import monotonic

from . import inference

SYSTEM = ('Return only a JSON proposal with asset, action, next_operation, reason, references. '
    'Use only the supplied ordered plan and observation references. Never add tools or arguments. '
    'Reasons: COVERAGE_REMAINING, CONFLICTING_SIGNALS, INSUFFICIENT_DATA, COVERAGE_COMPLETE. '
    'Continue with the next unobserved operation; finalize only when coverage is complete. '
    'UNKNOWN means INSUFFICIENT_DATA; FOUND with NO_SIGNAL means CONFLICTING_SIGNALS.')


def unique_object(pairs):
    value = {}
    for key, item in pairs:
        if key in value:
            raise ValueError('BEDROCK_RESPONSE')
        value[key] = item
    return value


class BedrockConverseConnector:
    """Caller injects a configured stub/client; production selector never uses it.

    Timeouts configure transport, not Python thread preemption. Deadline is checked
    before and after the call; abandoned/timeout reservations are never refunded.
    """
    def __init__(self, *, client, model_id, region, input_price_micro_usd, output_price_micro_usd):
        try:
            config = client.meta.config
            if (not isinstance(model_id, str) or not model_id.strip() or len(model_id)>256
                    or not isinstance(region, str) or not region.strip() or config.region_name != region
                    or config.connect_timeout != 2 or config.read_timeout != 5
                    or config.retries != {'mode':'standard','total_max_attempts':1}
                    or type(input_price_micro_usd) is not int or type(output_price_micro_usd) is not int
                    or input_price_micro_usd != inference.PRICE_MICRO_USD
                    or output_price_micro_usd != inference.PRICE_MICRO_USD):
                raise ValueError('BEDROCK_CONFIGURATION')
        except (AttributeError, TypeError):
            raise ValueError('BEDROCK_CONFIGURATION') from None
        self.client, self.model_id = client, model_id

    def infer(self, value):
        context = inference.checked_context(value).model_dump()
        started = monotonic()
        try:
            response = self.client.converse(modelId=self.model_id,
                system=[{'text': SYSTEM}], messages=[{'role':'user','content':[{'text':inference.canonical(context)}]}],
                inferenceConfig={'maxTokens':inference.OUTPUT_LIMIT,'temperature':0})
            if monotonic() - started >= 7 or response['stopReason'] != 'end_turn':
                raise ValueError('BEDROCK_RESPONSE')
            message, usage = response['output']['message'], response['usage']
            if (message['role'] != 'assistant' or len(message['content']) != 1
                    or set(message['content'][0]) != {'text'} or set(usage) != {'inputTokens','outputTokens','totalTokens'}
                    or any(type(v) is not int or v<0 for v in usage.values())
                    or usage['totalTokens'] != usage['inputTokens'] + usage['outputTokens']):
                raise ValueError('BEDROCK_RESPONSE')
            text = message['content'][0]['text']
            if not isinstance(text, str) or len(text.encode()) > 4096:
                raise ValueError('BEDROCK_RESPONSE')
            proposal = json.loads(text, object_pairs_hook=unique_object)
            return inference.validate_response({'proposal':proposal, 'usage':{
                'input_tokens':usage['inputTokens'], 'output_tokens':usage['outputTokens'],
                'cost_micro_usd':usage['totalTokens'] * inference.PRICE_MICRO_USD}}, context)
        except Exception:
            # Arbitrary transport/model bodies never reach logs, events or persistence.
            raise ValueError('BEDROCK_RESPONSE') from None
