import pandas as pd
from surprise import Dataset, Reader, SVD

class Recommender:
    def __init__(self):
        # Small demo dataset (user, item, rating)
        data = [
            (1, 1, 5), (1, 2, 3), (1, 3, 4),
            (2, 1, 4), (2, 2, 2), (2, 3, 5),
            (3, 1, 2), (3, 2, 5), (3, 3, 3)
        ]
        df = pd.DataFrame(data, columns=["user", "item", "rating"])
        reader = Reader(rating_scale=(1, 5))
        dataset = Dataset.load_from_df(df, reader)
        self.model = SVD()
        self.model.fit(dataset.build_full_trainset())

    def recommend(self, user_id: int, n: int = 5):
        # For demo we simply return top-n item IDs as strings
        return [f"item-{i}" for i in range(1, n + 1)]

_recommender = Recommender()

def get_recommendations(user_id: int, n: int = 5):
    return _recommender.recommend(user_id, n)
