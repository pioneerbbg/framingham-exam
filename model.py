"""autoresearch 唯一可以修改的檔案。必須提供 build_model()，回傳可 fit / predict_proba 的模型。"""
import numpy as np
from sklearn.compose import make_column_transformer
from sklearn.impute import SimpleImputer
from sklearn.linear_model import LogisticRegression
from sklearn.pipeline import make_pipeline
from sklearn.preprocessing import FunctionTransformer, StandardScaler

SKEWED = ["cigsPerDay", "totChol", "sysBP", "diaBP", "BMI", "glucose"]


def build_model():
    # 右偏欄位先取 log(1+x)，減少極端值的影響；其餘欄位不變
    log = make_column_transformer((FunctionTransformer(np.log1p), SKEWED), remainder="passthrough")
    return make_pipeline(log, SimpleImputer(strategy="median"), StandardScaler(),
                         LogisticRegression(C=0.01, max_iter=2000))
