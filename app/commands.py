import click
import feedparser
from datetime import datetime
from time import mktime
from flask.cli import with_appcontext
from .extensions import db
from .models import Article

FEEDS = {
    'Forbes': 'https://www.forbes.com/business/feed/',
    'CNBC': 'https://www.cnbc.com/id/100003114/device/rss/rss.html',
    'The Economist': 'https://www.economist.com/latest/rss.xml',
    'MarketWatch': 'https://www.marketwatch.com/rss/topstories',
    'Business Insider': 'https://www.businessinsider.com/rss',
}

@click.command('parse-feeds')
@with_appcontext
def parse_feeds_command():
    """Parse the RSS feeds and add new articles to the database."""
    for source, url in FEEDS.items():
        feed = feedparser.parse(url)
        for entry in feed.entries:
            if not Article.query.filter_by(link=entry.link).first():
                try:
                    published_time = datetime.fromtimestamp(mktime(entry.published_parsed))
                except AttributeError:
                    published_time = datetime.utcnow()

                article = Article(
                    title=entry.title,
                    link=entry.link,
                    summary=entry.summary,
                    published=published_time,
                    source=source
                )
                db.session.add(article)
    db.session.commit()
    print('Feeds parsed successfully.')

def init_app(app):
    app.cli.add_command(parse_feeds_command)