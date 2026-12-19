package fr.dragg.multiacebridge;

import android.app.Application;

/** Appli Android 1.1 : charge la langue avant tout écran, service ou widget. */
public final class BridgeApp extends Application {
    @Override
    public void onCreate() {
        super.onCreate();
        I18n.init(this);
    }
}
