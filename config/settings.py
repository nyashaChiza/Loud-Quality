from decouple import config, Csv


class Settings:
    ALLOWED_EXTENSIONS: list = config(
        "ALLOWED_EXTENSIONS",
        default="png,jpg,jpeg,gif,jfif,zip,rar,mp3,wma,m4a",
        cast=Csv(),
    )
    FREE_NEWS_API_KEY: str = config("FREE_NEWS_API_KEY")
    ART_FOLDER: str = config("ART_FOLDER", default="static/files/art")
    FILE_FOLDER: str = config("FILE_FOLDER", default="static/files")
    SINGLES_FOLDER: str = config("SINGLES_FOLDER", default="static/files/singles")
    ALBUMS_FOLDER: str = config("ALBUMS_FOLDER", default="static/files/albums")
    SECRET_KEY: str = config("SECRET_KEY")
    SQLALCHEMY_TRACK_MODIFICATIONS: bool = config(
        "SQLALCHEMY_TRACK_MODIFICATIONS", default=False, cast=bool
    )
    SQLALCHEMY_DATABASE_URI: str = config(
        "SQLALCHEMY_DATABASE_URI", default="sqlite:///Content.db"
    )


def get_settings() -> Settings:
    return Settings()
