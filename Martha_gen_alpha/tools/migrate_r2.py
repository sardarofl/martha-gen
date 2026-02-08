#!/usr/bin/env python3
import os
import sqlite3
from urllib.parse import urlparse
from utils.r2_uploader import upload_file

DB_PATH = '/home/ubuntu/clawd/Martha_gen_alpha/instance/martha_alpha.db'
UPLOADS_DIR = '/home/ubuntu/clawd/Martha_gen_alpha/uploads'


def get_settings(cur):
    cur.execute('SELECT key, value FROM settings')
    return {k: v for k, v in cur.fetchall()}


def is_local_url(url):
    if not url:
        return False
    return '/uploads/' in url


def filename_from_url(url):
    try:
        path = urlparse(url).path
        if '/uploads/' in path:
            return path.split('/uploads/')[1]
    except Exception:
        return None
    return None


def resolve_path(p):
    if not p:
        return None
    if os.path.isabs(p):
        return p
    # relative paths are stored like uploads/...
    return os.path.join('/home/ubuntu/clawd/Martha_gen_alpha', p)


def upload_and_get(local_path, settings, key_prefix='uploads'):
    local_path = resolve_path(local_path)
    if not local_path or not os.path.exists(local_path):
        return None
    filename = os.path.basename(local_path)
    key = f"{key_prefix}/{filename}"
    return upload_file(
        local_path,
        key=key,
        account_id=settings.get('r2_account_id'),
        access_key_id=settings.get('r2_access_key_id'),
        secret_access_key=settings.get('r2_secret_access_key'),
        bucket=settings.get('r2_bucket'),
        public_base_url=settings.get('r2_public_base_url'),
    )


def upload_from_url(url, settings, key_prefix='uploads'):
    try:
        import requests, tempfile
        resp = requests.get(url, timeout=30)
        if resp.status_code != 200:
            return None
        suffix = os.path.splitext(urlparse(url).path)[1] or '.jpg'
        fd, tmp = tempfile.mkstemp(suffix=suffix)
        with os.fdopen(fd, 'wb') as f:
            f.write(resp.content)
        new_url = upload_and_get(tmp, settings, key_prefix=key_prefix)
        os.remove(tmp)
        return new_url
    except Exception:
        return None


def main():
    con = sqlite3.connect(DB_PATH)
    cur = con.cursor()
    settings = get_settings(cur)
    if not settings.get('r2_public_base_url'):
        print('Missing R2 settings; abort')
        return

    updated = 0

    # Characters
    cur.execute('SELECT id, reference_image_url FROM characters')
    for cid, ref_url in cur.fetchall():
        if ref_url and not ref_url.startswith(settings['r2_public_base_url']):
            if is_local_url(ref_url):
                fname = filename_from_url(ref_url)
                local_path = os.path.join(UPLOADS_DIR, fname) if fname else None
                new_url = upload_and_get(local_path, settings, key_prefix='references')
                if new_url:
                    cur.execute('UPDATE characters SET reference_image_url=? WHERE id=?', (new_url, cid))
                    updated += 1

    # Posts images
    cur.execute('SELECT id, image_url, local_path, video_url, video_path, setting_image_url FROM posts')
    for pid, image_url, local_path, video_url, video_path, setting_image_url in cur.fetchall():
        # image_url
        if local_path and (not image_url or not image_url.startswith(settings['r2_public_base_url'])):
            new_url = upload_and_get(local_path, settings, key_prefix='images')
            if not new_url and image_url and image_url.startswith('http'):
                new_url = upload_from_url(image_url, settings, key_prefix='images')
            if new_url:
                cur.execute('UPDATE posts SET image_url=? WHERE id=?', (new_url, pid))
                updated += 1
        elif is_local_url(image_url):
            fname = filename_from_url(image_url)
            lp = os.path.join(UPLOADS_DIR, fname) if fname else None
            new_url = upload_and_get(lp, settings, key_prefix='images')
            if not new_url and image_url and image_url.startswith('http'):
                new_url = upload_from_url(image_url, settings, key_prefix='images')
            if new_url:
                cur.execute('UPDATE posts SET image_url=? WHERE id=?', (new_url, pid))
                updated += 1

        # setting_image_url
        if setting_image_url and is_local_url(setting_image_url):
            fname = filename_from_url(setting_image_url)
            lp = os.path.join(UPLOADS_DIR, fname) if fname else None
            new_url = upload_and_get(lp, settings, key_prefix='places')
            if new_url:
                cur.execute('UPDATE posts SET setting_image_url=? WHERE id=?', (new_url, pid))
                updated += 1

        # video_url from local
        if video_path and (not video_url or not video_url.startswith(settings['r2_public_base_url'])):
            new_url = upload_and_get(video_path, settings, key_prefix='videos')
            if not new_url and video_url and video_url.startswith('http'):
                new_url = upload_from_url(video_url, settings, key_prefix='videos')
            if new_url:
                cur.execute('UPDATE posts SET video_url=? WHERE id=?', (new_url, pid))
                updated += 1

    # Batch items
    cur.execute('SELECT id, image_url, local_path FROM batch_items')
    for bid, image_url, local_path in cur.fetchall():
        if local_path and (not image_url or not image_url.startswith(settings['r2_public_base_url'])):
            new_url = upload_and_get(local_path, settings, key_prefix='batches')
            if not new_url and image_url and image_url.startswith('http'):
                new_url = upload_from_url(image_url, settings, key_prefix='batches')
            if new_url:
                cur.execute('UPDATE batch_items SET image_url=? WHERE id=?', (new_url, bid))
                updated += 1
        elif is_local_url(image_url):
            fname = filename_from_url(image_url)
            lp = os.path.join(UPLOADS_DIR, fname) if fname else None
            new_url = upload_and_get(lp, settings, key_prefix='batches')
            if not new_url and image_url and image_url.startswith('http'):
                new_url = upload_from_url(image_url, settings, key_prefix='batches')
            if new_url:
                cur.execute('UPDATE batch_items SET image_url=? WHERE id=?', (new_url, bid))
                updated += 1

    con.commit()
    con.close()
    print(f"Updated {updated} records with R2 URLs")


if __name__ == '__main__':
    main()
