from src.load_data import load_clean
from src.eda import run_eda
from src import user_cf, item_cf, svd_model, content_based
from src.evaluate import precision_at_k, recall_at_k

def main():
    print("Loading data...")
    ratings, movies = load_clean()
    run_eda(ratings, movies)

    user_id = int(ratings.userId.value_counts().index[0])
    print(f"\nRecommendations for user {user_id}\n")

    # Skip dense CF — too big for 25M dataset
    # print("── User-based CF ──")
    # mat, sim = user_cf.build(ratings)
    # print(user_cf.recommend(mat, sim, movies, user_id))

    # print("\n── Item-based CF ──")
    # mat2, sim2 = item_cf.build(ratings)
    # print(item_cf.recommend(mat2, sim2, movies, user_id))

    print("\n── SVD ──")
    model = svd_model.train(ratings)
    print(svd_model.recommend(model, ratings, movies, user_id))

    print("\n── Similar to movie 1 ──")
    movies_c, sim_c = content_based.build(movies)
    print(content_based.similar_movies(movies_c, sim_c, movie_id=1))


if __name__ == "__main__":
    main()