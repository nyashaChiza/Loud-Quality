import logging

import requests
from flask import Blueprint, abort, render_template

from helpers.news_api import get_article, get_news

news = Blueprint("news", __name__)
log = logging.getLogger(__name__)


@news.route("/news")
def index():
    try:
        articles = get_news()
        error = None
    except requests.RequestException:
        log.exception("Failed to fetch news list")
        articles, error = [], "We couldn't load the latest news right now. Please try again shortly."
    return render_template("news/index.html", articles=articles, error=error)


@news.route("/news/<string:uuid>")
def details(uuid):
    try:
        article = get_article(uuid)
    except requests.RequestException:
        log.exception("Failed to fetch article %s", uuid)
        return render_template(
            "news/details.html",
            article=None,
            error="We couldn't load this article right now. Please try again shortly.",
        ), 502
    if article is None:
        abort(404)
    return render_template("news/details.html", article=article, error=None)
