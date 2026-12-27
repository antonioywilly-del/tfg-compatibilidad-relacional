"""Preprocesado ajustado en train y simetría A/B sin usar identidades."""
import numpy as np
import pandas as pd
from sklearn.compose import ColumnTransformer
from sklearn.pipeline import Pipeline
from sklearn.impute import SimpleImputer
from sklearn.preprocessing import OneHotEncoder, StandardScaler
from sklearn.dummy import DummyRegressor
from sklearn.linear_model import Ridge
from sklearn.ensemble import RandomForestRegressor, GradientBoostingRegressor
from tfg.features.pairs import build, swap, assert_feature_contract

class SymmetricRegressor:
    def __init__(self, model="ridge", derived=True, drop_blocks=(), seed=20260927):
        self.model, self.derived, self.drop_blocks, self.seed = model, derived, drop_blocks, seed

    def fit(self, frame, y):
        x, lineage = build(frame,self.derived,self.drop_blocks)
        reverse,_ = build(swap(frame),self.derived,self.drop_blocks)
        assert_feature_contract(x.columns,lineage)
        self.feature_names_ = list(x.columns)
        from tfg.data.schema import FIELDS
        cats = [n for n in x if n in FIELDS and FIELDS[n].kind == "string"]
        nums = [n for n in x if n not in cats]
        numeric = Pipeline([("impute",SimpleImputer(strategy="median",keep_empty_features=True,add_indicator=True)),("scale",StandardScaler())])
        categorical = Pipeline([("impute",SimpleImputer(strategy="constant",fill_value="ausente",keep_empty_features=True)),("encode",OneHotEncoder(handle_unknown="ignore",sparse_output=False))])
        preprocess = ColumnTransformer([("numeric",numeric,nums),("categorical",categorical,cats)])
        models = {"dummy":DummyRegressor(),"ridge":Ridge(alpha=10),
                  "random_forest":RandomForestRegressor(n_estimators=100,min_samples_leaf=8,max_depth=6,random_state=self.seed,n_jobs=1),
                  "gradient_boosting":GradientBoostingRegressor(n_estimators=80,max_depth=2,min_samples_leaf=8,learning_rate=.04,random_state=self.seed)}
        if self.model not in models:
            raise ValueError("Modelo desconocido")
        self.pipeline_ = Pipeline([("preprocess",preprocess),("model",models[self.model])])
        # Peso total por relación = 1; no duplicar artificialmente el tamaño efectivo.
        augmented = pd.concat([x,reverse],ignore_index=True).replace({None:np.nan})
        self.pipeline_.fit(augmented,np.tile(np.asarray(y,float),2),model__sample_weight=np.full(len(augmented),.5))
        return self

    def predict(self, frame):
        x,_ = build(frame,self.derived,self.drop_blocks)
        reverse,_ = build(swap(frame),self.derived,self.drop_blocks)
        p = (self.pipeline_.predict(x.replace({None:np.nan}))+self.pipeline_.predict(reverse.replace({None:np.nan})))/2
        return np.clip(p,0,100)
