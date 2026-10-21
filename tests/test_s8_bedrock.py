import json
from types import SimpleNamespace

import pytest
from ixtli import bedrock, inference
from test_s8_inference import context


class Stub:
    def __init__(self):
        self.meta=SimpleNamespace(config=SimpleNamespace(region_name='synthetic-region',connect_timeout=2,
            read_timeout=5,retries={'mode':'standard','total_max_attempts':1}))
        proposal=inference.ScriptedProvider().infer(context())['proposal']
        self.response={'output':{'message':{'role':'assistant','content':[{'text':json.dumps(proposal)}]}},
            'stopReason':'end_turn','usage':{'inputTokens':100,'outputTokens':50,'totalTokens':150}}
        self.calls=[]
    def converse(self,**request):
        self.calls.append(request)
        return self.response


def connector(stub,**changes):
    return bedrock.BedrockConverseConnector(**({'client':stub,'model_id':'synthetic-model',
        'region':'synthetic-region','input_price_micro_usd':2,'output_price_micro_usd':2}|changes))


def test_converse_request_response_uses_only_minimal_context():
    stub=Stub(); result=connector(stub).infer(context())
    assert result['usage']=={'input_tokens':100,'output_tokens':50,'cost_micro_usd':300}
    request=stub.calls[0]
    assert set(request)=={'modelId','system','messages','inferenceConfig'}
    assert request['inferenceConfig']=={'maxTokens':512,'temperature':0}
    assert json.loads(request['messages'][0]['content'][0]['text'])==context()
    assert 'toolConfig' not in request and 'additionalModelRequestFields' not in request
    assert len(stub.calls)==1


@pytest.mark.parametrize('field,value',[('connect_timeout',60),('read_timeout',60),('region_name','other'),
    ('retries',{'mode':'standard','total_max_attempts':2}),('retries',{'max_attempts':0})])
def test_transport_configuration_must_disable_implicit_retries(field,value):
    stub=Stub(); setattr(stub.meta.config,field,value)
    with pytest.raises(ValueError): connector(stub)
    assert not stub.calls


@pytest.mark.parametrize('change',[{'model_id':''},{'region':''},{'input_price_micro_usd':None},
    {'output_price_micro_usd':None},{'input_price_micro_usd':True},{'output_price_micro_usd':3}])
def test_missing_model_region_or_price_rejects_before_call(change):
    stub=Stub()
    with pytest.raises(ValueError): connector(stub,**change)
    assert not stub.calls


@pytest.mark.parametrize('case',['empty','tool','truncated','filtered','unknown','usage','boolean','over',
    'cache','malformed','duplicate','raw','foreign','timeout','exception'])
def test_bad_response_is_neutral_and_never_retried(case,monkeypatch):
    stub=Stub()
    if case=='empty': stub.response={}
    if case=='tool': stub.response['output']['message']['content']=[{'toolUse':{'input':'private-canary'}}]
    if case in ('truncated','filtered','unknown'): stub.response['stopReason']={'truncated':'max_tokens','filtered':'content_filtered','unknown':'unknown'}[case]
    if case=='usage': stub.response['usage']['totalTokens']=999
    if case=='boolean': stub.response['usage']['inputTokens']=True
    if case=='over': stub.response['usage']={'inputTokens':2000,'outputTokens':0,'totalTokens':2000}
    if case=='cache': stub.response['usage']['cacheReadInputTokens']=1
    if case in ('malformed','duplicate','raw','foreign'):
        text={'malformed':'bad private-canary','duplicate':'{"asset":"a","asset":"b"}',
            'raw':'x'*4097,'foreign':json.dumps(inference.ScriptedProvider().infer(context())['proposal']|{'asset':'foreign.test'})}[case]
        stub.response['output']['message']['content'][0]['text']=text
    if case=='timeout':
        ticks=iter([0,8]); monkeypatch.setattr(bedrock,'monotonic',lambda:next(ticks))
    if case=='exception':
        def error(**kwargs): stub.calls.append(kwargs); raise TimeoutError('private-canary')
        stub.converse=error
    with pytest.raises(ValueError,match='^BEDROCK_RESPONSE$') as error:
        connector(stub).infer(context())
    assert 'private-canary' not in str(error.value) and len(stub.calls)==1
