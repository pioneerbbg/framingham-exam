"""autoresearch 唯一可以修改的檔案。必須提供 build_model()，回傳可 fit / predict_proba 的模型。"""
from sklearn.ensemble import HistGradientBoostingClassifier


def build_model():
    # 淺樹＋低學習率，避免在五百多個事件上過度配適；缺值由樹自行處理
    return HistGradientBoostingClassifier(max_depth=2, learning_rate=0.04, max_iter=150,
                                          l2_regularization=5, random_state=0)
