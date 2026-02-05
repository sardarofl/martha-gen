# scheduler_daemon.py - background scheduler for posting
import time
from datetime import datetime
from app import create_app
from models import db, Post
from utils.social_poster import post_to_instagram, post_to_tiktok

CHECK_INTERVAL = 60  # seconds


def process_scheduled_posts(app):
    with app.app_context():
        now = datetime.utcnow()
        posts = Post.query.filter(Post.status == 'scheduled', Post.scheduled_for <= now).all()
        for post in posts:
            caption = (post.caption or '') + '\n\n' + (post.hashtags or '')
            success_instagram = True
            success_tiktok = True

            if not post.instagram_posted:
                ok, url = post_to_instagram(post, caption)
                if ok:
                    post.instagram_posted = True
                    post.instagram_url = url
                    post.instagram_posted_at = datetime.utcnow()
                else:
                    success_instagram = False

            if not post.tiktok_posted:
                ok, url = post_to_tiktok(post, caption)
                if ok:
                    post.tiktok_posted = True
                    post.tiktok_url = url
                    post.tiktok_posted_at = datetime.utcnow()
                else:
                    success_tiktok = False

            if success_instagram or success_tiktok:
                post.status = 'posted'
                post.posted_at = datetime.utcnow()
            else:
                post.status = 'failed'

        db.session.commit()


def main():
    app = create_app()
    while True:
        try:
            process_scheduled_posts(app)
        except Exception as e:
            print(f"Scheduler error: {e}")
        time.sleep(CHECK_INTERVAL)


if __name__ == '__main__':
    main()
