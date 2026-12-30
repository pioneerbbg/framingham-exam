"""autoresearch 唯一可以修改的檔案。必須提供 build_model()，回傳可 fit / predict_proba 的模型。"""
from sklearn.impute import SimpleImputer
from sklearn.linear_model import LogisticRegression
from sklearn.pipeline import make_pipeline
from sklearn.preprocessing import StandardScaler


def build_model():
    # 中位數補值 → 標準化 → logistic regression；三步都只在訓練折上 fit
    return make_pipeline(SimpleImputer(strategy="median", add_indicator=True), StandardScaler(),
                         LogisticRegression(C=0.01, max_iter=2000))
