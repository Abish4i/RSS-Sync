from flask import render_template, redirect, url_for, request, flash
from app.main import bp
from app.extensions import db
from app.models import Article, Tag

@bp.route('/')
def index():
    page = request.args.get('page', 1, type=int)
    articles = Article.query.order_by(Article.published.desc()).paginate(page=page, per_page=20)
    return render_template('index.html', articles=articles)

@bp.route('/bookmark/<int:article_id>', methods=['POST'])
def bookmark(article_id):
    article = Article.query.get_or_404(article_id)
    article.bookmarked = not article.bookmarked
    db.session.commit()
    flash(f'Article {"bookmarked" if article.bookmarked else "unbookmarked"}.', 'success')
    return redirect(request.referrer or url_for('main.index'))

@bp.route('/tag/<int:article_id>', methods=['POST'])
def add_tag(article_id):
    article = Article.query.get_or_404(article_id)
    tag_name = request.form.get('tag')
    if tag_name:
        tag = Tag.query.filter_by(name=tag_name).first()
        if not tag:
            tag = Tag(name=tag_name)
            db.session.add(tag)
        if tag not in article.tags:
            article.tags.append(tag)
            db.session.commit()
            flash(f'Article tagged with "{tag_name}".', 'success')
        else:
            flash(f'Article already tagged with "{tag_name}".', 'info')
    return redirect(request.referrer or url_for('main.index'))

@bp.route('/bookmarks')
def bookmarks():
    page = request.args.get('page', 1, type=int)
    articles = Article.query.filter_by(bookmarked=True).order_by(Article.published.desc()).paginate(page=page, per_page=20)
    return render_template('index.html', articles=articles, title='Bookmarks')

@bp.route('/tag/<tag_name>')
def tagged_articles(tag_name):
    tag = Tag.query.filter_by(name=tag_name).first_or_404()
    page = request.args.get('page', 1, type=int)
    articles = tag.articles.order_by(Article.published.desc()).paginate(page=page, per_page=20)
    return render_template('index.html', articles=articles, title=f'Tagged: {tag_name}')