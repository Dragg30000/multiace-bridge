package fr.dragg.multiacebridge;

import android.content.Context;
import android.graphics.Matrix;
import android.graphics.RectF;
import android.graphics.drawable.Drawable;
import android.view.GestureDetector;
import android.view.MotionEvent;
import android.view.ScaleGestureDetector;
import android.widget.ImageView;

/**
 * Image de la caméra zoomable : pincer pour zoomer (jusqu'à ×5), glisser
 * pour se déplacer, double-toucher pour zoomer ×2.5 ou revenir à l'image
 * entière. Un simple toucher reste un clic (masquer/afficher les infos).
 * Le zoom est gardé quand une nouvelle image de la caméra arrive.
 */
final class ZoomImageView extends ImageView {

    static final float MAX_ZOOM = 5f;

    private final ScaleGestureDetector scaler;
    private final GestureDetector gestures;
    private float zoom = 1f;
    private float panX;
    private float panY;
    private int lastW = -1;
    private int lastH = -1;

    ZoomImageView(Context context) {
        super(context);
        setScaleType(ScaleType.MATRIX);
        scaler = new ScaleGestureDetector(context, new ScaleGestureDetector.SimpleOnScaleGestureListener() {
            @Override public boolean onScale(ScaleGestureDetector d) {
                zoomAround(d.getScaleFactor(), d.getFocusX(), d.getFocusY());
                return true;
            }
        });
        gestures = new GestureDetector(context, new GestureDetector.SimpleOnGestureListener() {
            @Override public boolean onSingleTapConfirmed(MotionEvent e) {
                performClick();
                return true;
            }
            @Override public boolean onDoubleTap(MotionEvent e) {
                if (zoom > 1.01f) {
                    resetZoom();
                } else {
                    zoomAround(2.5f, e.getX(), e.getY());
                }
                return true;
            }
            @Override public boolean onScroll(MotionEvent a, MotionEvent b, float dx, float dy) {
                if (zoom > 1.01f) {
                    panX -= dx;
                    panY -= dy;
                    apply();
                }
                return true;
            }
        });
    }

    boolean isZoomed() {
        return zoom > 1.01f;
    }

    void resetZoom() {
        zoom = 1f;
        panX = 0;
        panY = 0;
        apply();
    }

    private void zoomAround(float factor, float fx, float fy) {
        float next = Math.max(1f, Math.min(MAX_ZOOM, zoom * factor));
        float applied = next / zoom;
        // Le point sous les doigts reste en place.
        float cx = getWidth() / 2f;
        float cy = getHeight() / 2f;
        panX = (panX + cx - fx) * applied - (cx - fx);
        panY = (panY + cy - fy) * applied - (cy - fy);
        zoom = next;
        apply();
    }

    @Override public boolean onTouchEvent(MotionEvent event) {
        scaler.onTouchEvent(event);
        gestures.onTouchEvent(event);
        if (zoom > 1.01f && getParent() != null) {
            getParent().requestDisallowInterceptTouchEvent(true);
        }
        return true;
    }

    @Override public boolean performClick() {
        return super.performClick();
    }

    @Override public void setImageDrawable(Drawable drawable) {
        super.setImageDrawable(drawable);
        Drawable d = getDrawable();
        int w = d == null ? -1 : d.getIntrinsicWidth();
        int h = d == null ? -1 : d.getIntrinsicHeight();
        if (w != lastW || h != lastH) {
            lastW = w;
            lastH = h;
        }
        apply();
    }

    @Override protected void onSizeChanged(int w, int h, int ow, int oh) {
        super.onSizeChanged(w, h, ow, oh);
        apply();
    }

    /** Image entière centrée (comme FIT_CENTER), puis zoom et déplacement bornés. */
    private void apply() {
        Drawable d = getDrawable();
        int vw = getWidth();
        int vh = getHeight();
        if (d == null || vw <= 0 || vh <= 0 || d.getIntrinsicWidth() <= 0 || d.getIntrinsicHeight() <= 0) {
            return;
        }
        float iw = d.getIntrinsicWidth();
        float ih = d.getIntrinsicHeight();
        float fit = Math.min(vw / iw, vh / ih);
        float scale = fit * zoom;
        float sw = iw * scale;
        float sh = ih * scale;
        float maxX = Math.max(0, (sw - vw) / 2f);
        float maxY = Math.max(0, (sh - vh) / 2f);
        panX = Math.max(-maxX, Math.min(maxX, panX));
        panY = Math.max(-maxY, Math.min(maxY, panY));
        Matrix m = new Matrix();
        m.setScale(scale, scale);
        m.postTranslate((vw - sw) / 2f + panX, (vh - sh) / 2f + panY);
        setImageMatrix(m);
    }

    /** Pour les tests : rectangle affiché de l'image. */
    RectF displayedRect() {
        Drawable d = getDrawable();
        if (d == null) {
            return new RectF();
        }
        RectF r = new RectF(0, 0, d.getIntrinsicWidth(), d.getIntrinsicHeight());
        getImageMatrix().mapRect(r);
        return r;
    }
}
