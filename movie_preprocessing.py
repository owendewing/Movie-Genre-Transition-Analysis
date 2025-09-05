import random
import pandas as pd
from collections import Counter

random.seed(42)

#loading in ratings dataset
ratings = pd.read_csv('/Users/owendewing/Desktop/Math 460 Final Project/ml-100k/u.data', names = ['userID', 'itemID', 'rating', 'timestamp'], sep='\t')

genres = ["unknown", "Action", "Adventure", "Animation", "Children's", "Comedy", "Crime", "Documentary", "Drama", "Fantasy",
              "Film-Noir", "Horror", "Musical", "Mystery", "Romance", "Sci-Fi", "Thriller", "War", "Western"]

#loading in movies dataset
movies = pd.read_csv('/Users/owendewing/Desktop/Math 460 Final Project/ml-100k/u.item', names = ['movieID', 'movieTitle', 'release_date', 'video_release_date',
                                                          'IMDb_URL'] + genres, sep='|', 
                                                           encoding='latin-1', header=None)
#dropping unneeded columns
movies = movies.drop(columns= ["video_release_date", "IMDb_URL", "release_date", "movieTitle"])

#assigning a primary genre to movies, and dealing with movies with multiple genres
def assign_primary_genre(row):
    list_of_genres = []
    for genre in genres: 
        if row[genre] == 1:
            list_of_genres.append(genre)
    if len(list_of_genres) == 1:
        return list_of_genres[0]
    elif len(list_of_genres) > 1:
        return random.choice(list_of_genres)
    return "unknown"
    
#cleaning movies through dropping lesser populated genres, unknown genres, and specific genre columns
movies["Genre"] = movies.apply(assign_primary_genre, axis=1)
movies = movies[movies['Genre'] != 'unknown']
top_genres = movies['Genre'].value_counts()
genres_for_matrix = top_genres.head(10).index.tolist()
movies = movies[movies['Genre'].isin(genres_for_matrix)]
movies = movies.drop(columns=genres)
# print(top_genres)

removed_movies_from_dataset = 1700 - len(movies)
# print(f"There were {removed_movies_from_dataset} movies that were removed from the dataset")

#merging/sorting datasets
ratings_with_genres = pd.merge(ratings, movies, left_on="itemID", right_on="movieID")
ratings_with_genres = ratings_with_genres.sort_values(['userID', 'timestamp'])
# user_review_counts = ratings_with_genres['userID'].value_counts()

#creating matrix probabilities
transition_counts = Counter()

grouped = ratings_with_genres.groupby('userID')

# Counts transitions for each user
for user_id, group in grouped:
    genres = group.sort_values('timestamp')['Genre'].tolist()
    for i in range(len(genres) - 1):
        from_genre = genres[i]
        to_genre = genres[i + 1]
        if from_genre in genres_for_matrix and to_genre in genres_for_matrix:
            transition_counts[(from_genre, to_genre)] += 1

# Create a DataFrame with rows and columns as top genres
transition_df = pd.DataFrame(0, index=genres_for_matrix, columns=genres_for_matrix, dtype=float)

# Populates matrix with transition counts
for (from_genre, to_genre), count in transition_counts.items():
    transition_df.loc[from_genre, to_genre] += count

# Normalize each row to get probabilities
transition_matrix = transition_df.div(transition_df.sum(axis=0), axis=1)

print(transition_matrix)

transition_matrix.to_csv('transition_matrix.csv')