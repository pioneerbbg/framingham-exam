"""autoresearch 唯一可以修改的檔案。必須提供 build_model()，回傳可 fit / predict_proba 的模型。"""
from sklearn.ensemble import HistGradientBoostingClassifier, VotingClassifier
from sklearn.impute import SimpleImputer
from sklearn.linear_model import LogisticRegression
from sklearn.pipeline import make_pipeline
from sklearn.preprocessing import StandardScaler


def build_model():
    # 兩個模型預測機率取平均：線性模型穩定，淺層提升樹補捉非線性
    lr = make_pipeline(SimpleImputer(strategy="median"), StandardScaler(),
                       LogisticRegression(C=0.01, max_iter=2000))
    gb = HistGradientBoostingClassifier(max_depth=2, learning_rate=0.04, max_iter=150,
                                        l2_regularization=5, random_state=0)
    return VotingClassifier([("lr", lr), ("gb", gb)], voting="soft", weights=[2, 1])
