from io import BytesIO
from flask import Blueprint, request, session, redirect, url_for, abort, flash, Response
from PIL import Image, ImageOps
from app.models.database import get_db

bp=Blueprint('identity',__name__)
FRAMES=('orbit','gold','ice','plain')
LIMITS={'portrait':(512,512),'cover':(2048,1200)}

def encode(file,kind):
    data=file.read(8*1024**2+1)
    if len(data)>8*1024**2: raise ValueError()
    with Image.open(BytesIO(data),formats=['JPEG','PNG','WEBP']) as pic:
        if pic.width*pic.height>25000000: raise ValueError()
        pic=ImageOps.exif_transpose(pic)
        pic.thumbnail(LIMITS[kind],Image.Resampling.LANCZOS)
        out=BytesIO()
        pic.convert('RGBA').save(out,'WEBP',quality=90)
        return out.getvalue()

@bp.post('/profile/design')
def design():
    uid=session.get('user_id')
    if not uid: return redirect(url_for('auth.login'))
    frame=request.form.get('frame')
    if frame not in FRAMES: abort(400)
    changes={'frame':frame}
    try:
        for kind in LIMITS:
            file=request.files.get(kind)
            if request.form.get('clear_'+kind): changes[kind]=None
            elif file: changes[kind]=encode(file,kind)
    except (ValueError,OSError,Image.DecompressionBombError,SyntaxError,EOFError):
        flash('bad_pic')
        return redirect(url_for('main.profile'))
    with get_db() as db:
        db.execute('INSERT OR IGNORE INTO designs(user_id) VALUES (?)',(uid,))
        fields=','.join(k+'=?' for k in changes)
        db.execute('UPDATE designs SET '+fields+' WHERE user_id=?',(*changes.values(),uid))
    flash('saved')
    return redirect(url_for('main.profile'))

@bp.get('/profile/image/<kind>')
def image(kind):
    if kind not in LIMITS or not session.get('user_id'): abort(404)
    with get_db() as db:
        row=db.execute('SELECT '+kind+' FROM designs WHERE user_id=?',(session['user_id'],)).fetchone()
    if not row or not row[0]: abort(404)
    return Response(row[0],mimetype='image/webp',headers={'Cache-Control':'private, no-store'})
