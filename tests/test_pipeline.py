import copy
import json
import numpy as np
import pandas as pd
import pytest
from tfg.data.synthetic import generate
from tfg.data.schema import FIELDS, validate, export_schema
from tfg.data.target import quality
from tfg.features.pairs import build, swap, assert_feature_contract
from tfg.evaluation.splits import component_groups, person_disjoint_folds, assert_disjoint
from tfg.compatibility.models import SymmetricRegressor
from tfg.evaluation.metrics import metrics

@pytest.fixture
def records():
    return generate(30,42)

def test_reproducible(records):
    assert records == generate(30,42)
    assert records != generate(30,43)
    assert {r['estado_relacion'] for r in records} == {'actual','finalizada'}

@pytest.mark.parametrize('a,b,expected',[(0,0,0),(0,1,0),(1,1,100),(.2,.8,32)])
def test_target(a,b,expected):
    assert quality(a,b) == pytest.approx(expected)
    assert quality(a,b) == quality(b,a)

@pytest.mark.parametrize('value',[None,-1,1.01,float('nan')])
def test_bad_target(value):
    with pytest.raises(ValueError): quality(value,.5)

@pytest.mark.parametrize('field,value',[("email","private@example.test"),("duracion_relacion_meses",.5),("consentimiento_b",False),("satisfaccion_a",None),("a_edad",-5),("a_edad",None),("a_big_five_o",float('nan')),("a_estudios","inventado"),("calidad_relacion_0_100",101)])
def test_invalid_records(records,field,value):
    records[0][field]=value
    with pytest.raises(ValueError): validate(records)

def test_duplicate_and_missing_identity(records):
    with pytest.raises(ValueError): validate(records+[copy.deepcopy(records[0])])
    records[0]['person_a_id']=''
    with pytest.raises(ValueError): validate(records)

def test_t1_control_visual_invariance(records):
    df=pd.DataFrame(records)
    x,lineage=build(df)
    for n,s in FIELDS.items():
        if s.role != 'T0_RAW': df[n]='poison'
    other,_=build(df)
    pd.testing.assert_frame_equal(x,other)
    assert_feature_contract(x.columns,lineage)
    for bad in ['calidad_relacion_0_100','estado_relacion','person_a_id','atraccion_a_b','unknown']:
        with pytest.raises(ValueError): assert_feature_contract([bad],lineage)

def test_graph_transitive_cross_role():
    frame=pd.DataFrame({'person_a_id':['A','C','D','Y','Z'],'person_b_id':['B','B','C','X','Y']})
    g=component_groups(frame)
    assert len(set(g[:3]))==1 and len(set(g[3:]))==1 and g[0]!=g[3]
    for train,test in person_disjoint_folds(frame,2): assert_disjoint(frame.iloc[train],frame.iloc[test])
    with pytest.raises(ValueError): list(person_disjoint_folds(frame.iloc[:3],2))
    with pytest.raises(ValueError): assert_disjoint(frame.iloc[:1],frame.iloc[1:2])

def test_folds_cover_each_relationship_once(records):
    df=pd.DataFrame(records)
    folds=list(person_disjoint_folds(df,5))
    assert sorted(np.concatenate([te for _,te in folds]).tolist())==list(range(len(df)))
    for tr,te in folds: assert_disjoint(df.iloc[tr],df.iloc[te])

@pytest.mark.parametrize('block',['personalidad','apego','valores','estilo_de_vida','proyecto_vital','expectativas','preferencias'])
def test_ablation_removes_dependent_features(records,block):
    x,lineage=build(pd.DataFrame(records),drop_blocks=(block,))
    assert not any(FIELDS[s].block==block for sources in lineage.values() for s in sources)

def test_pair_math_and_missing(records):
    df=pd.DataFrame(records)
    from tfg.data.schema import INTERESTS
    for s in 'ab':
        for n in INTERESTS: df[f'{s}_interes_{n}']=0
    x,_=build(df)
    assert x.par_jaccard_intereses.isna().all()
    df['a_interes_deporte']=1
    df['b_interes_deporte']=1
    x,_=build(df)
    assert (x.par_jaccard_intereses==1).all()
    df['b_interes_deporte']=None
    assert build(df)[0].par_jaccard_intereses.isna().all()

@pytest.mark.parametrize('model',['dummy','ridge','random_forest','gradient_boosting'])
def test_models_symmetry_bounds(records,model):
    df=pd.DataFrame(records)
    train,test=next(person_disjoint_folds(df,3))
    est=SymmetricRegressor(model).fit(df.iloc[train],df.iloc[train].calidad_relacion_0_100)
    p=est.predict(df.iloc[test])
    np.testing.assert_allclose(p,est.predict(swap(df.iloc[test])))
    assert np.isfinite(p).all() and ((p>=0)&(p<=100)).all()

def test_preprocessing_fits_train_only(records):
    df=pd.DataFrame(records)
    df['a_edad']=20
    df['b_edad']=40
    est=SymmetricRegressor('ridge',False).fit(df,df.calidad_relacion_0_100)
    prep=est.pipeline_.named_steps['preprocess']
    imputer=prep.named_transformers_['numeric'].named_steps['impute']
    before=imputer.statistics_.copy()
    test=df.copy()
    test['a_edad']=99
    test['a_estudios']='categoria_nueva'
    est.predict(test)
    np.testing.assert_array_equal(before,imputer.statistics_)
    numeric=prep.transformers_[0][2]
    assert before[numeric.index('a_edad')]==30

def test_schema_export(tmp_path):
    path=tmp_path/'schema.json'
    export_schema(path)
    schema=json.loads(path.read_text(encoding='utf-8'))
    assert set(schema['required'])==set(FIELDS)
    assert schema['additionalProperties'] is False

def test_constant_metrics():
    result=metrics([1,2,3],[2,2,2])
    assert result['pearson'] is None and result['spearman'] is None

def test_directional_preferences(records):
    df=pd.DataFrame(records)
    for side in 'ab':
        df[f'{side}_edad']=30
        df[f'{side}_preferencia_edad_min']=25
        df[f'{side}_preferencia_edad_max']=35
        df[f'{side}_distancia_maxima_km']=100
        df[f'{side}_preferencia_hijos']='indiferente'
        df[f'{side}_deseo_hijos']='si'
        df[f'{side}_preferencia_objetivo_relacional']='estable'
        df[f'{side}_objetivo_relacional']='estable'
        for pref,actual in [('preferencia_rutina_pareja','preferencia_rutina'),('preferencia_ocio_nocturno_pareja','frecuencia_ocio_nocturno'),('preferencia_valor_familia_pareja','valor_familia')]:
            df[f'{side}_{pref}']=.5
            df[f'{side}_{actual}']=.5
    df['distancia_aproximada_km']=50
    x,_=build(df)
    assert (x.par_ajuste_reciproco==1).all()
    df['a_preferencia_edad_min']=31
    x,_=build(df)
    np.testing.assert_allclose(x.par_ajuste_a_b,6/7)
    np.testing.assert_allclose(x.par_ajuste_b_a,1)
    reverse,_=build(swap(df))
    np.testing.assert_allclose(x.par_ajuste_a_b,reverse.par_ajuste_b_a)
    np.testing.assert_allclose(x.par_ajuste_reciproco,reverse.par_ajuste_reciproco)
