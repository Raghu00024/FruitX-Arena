class LeaderboardManager:
    def __init__(self, database):
        self.database = database

    def get_top_scores(self, limit=10):
        records = self.database.get_top_leaderboard(limit)
        return [
            {"rank": idx + 1, **dict(record)}
            for idx, record in enumerate(records)
        ]

    def submit_score(self, profile, score):
        self.database.submit_score(profile, score)

    def get_player_history(self, profile):
        records = self.database.get_user_history(profile.username)
        return [dict(record) for record in records]

    def get_player_rank(self, profile):
        return self.database.get_user_rank(profile.username, profile.high_score)

    def get_player_summary(self, profile):
        return {
            "username": profile.username,
            "current_score": self.database.get_user_latest_score(profile.username),
            "best_score": profile.high_score,
            "rank": self.get_player_rank(profile),
            "games_played": self.database.get_user_history_count(profile.username),
            "last_played": self.database.get_user_last_played(profile.username),
            "leaderboard_position": self.get_player_rank(profile),
        }
