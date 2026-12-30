"""基準模型：logistic regression（固定不動，供最後比較）。"""
from sklearn.impute import SimpleImputer
from sklearn.linear_model import LogisticRegression
from sklearn.pipeline import make_pipeline
from sklearn.preprocessing import StandardScaler


def build_model():
    # 中位數補值 → 標準化 → logistic regression；三步都只在訓練折上 fit
    return make_pipeline(SimpleImputer(strategy="median"), StandardScaler(),
                         LogisticRegression(max_iter=2000))
