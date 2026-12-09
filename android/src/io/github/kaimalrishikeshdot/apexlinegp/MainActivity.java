package io.github.kaimalrishikeshdot.apexlinegp;

import android.app.Activity;
import android.content.ActivityNotFoundException;
import android.content.Intent;
import android.graphics.Color;
import android.net.Uri;
import android.os.Build;
import android.os.Bundle;
import android.view.View;
import android.view.Window;
import android.view.WindowInsets;
import android.view.WindowManager;
import android.webkit.ValueCallback;
import android.webkit.WebResourceError;
import android.webkit.WebResourceRequest;
import android.webkit.WebSettings;
import android.webkit.WebView;
import android.webkit.WebViewClient;
import android.widget.FrameLayout;
import android.widget.Toast;

import java.lang.reflect.InvocationHandler;
import java.lang.reflect.Method;
import java.lang.reflect.Proxy;

/**
 * Apex Line GP for Android.
 * Loads the live game from GitHub Pages, so every update to the website reaches the app
 * without a new Play Store release. If there is no connection on the first launch, a copy
 * of the game bundled inside the app is used instead.
 */
public class MainActivity extends Activity {
    static final String GAME_URL = "https://kaimalrishikesh-dot.github.io/apex-line-gp/";
    static final String GAME_HOST = "kaimalrishikesh-dot.github.io";
    static final String OFFLINE_URL = "file:///android_asset/offline.html";

    private WebView web;
    private FrameLayout root;
    private boolean usingOffline = false;
    private long lastBack = 0;
    private Object backCallback;

    @Override
    protected void onCreate(Bundle state) {
        super.onCreate(state);
        Window w = getWindow();
        w.addFlags(WindowManager.LayoutParams.FLAG_KEEP_SCREEN_ON | WindowManager.LayoutParams.FLAG_FULLSCREEN);
        allowCutoutArea(w);

        root = new FrameLayout(this);
        root.setBackgroundColor(Color.BLACK);
        web = new WebView(this);
        web.setBackgroundColor(Color.BLACK);
        root.addView(web, new FrameLayout.LayoutParams(-1, -1));
        setContentView(root);
        keepClearOfCutout();

        WebSettings s = web.getSettings();
        s.setJavaScriptEnabled(true);
        s.setDomStorageEnabled(true);
        s.setDatabaseEnabled(true);
        s.setMediaPlaybackRequiresUserGesture(false);
        s.setLoadWithOverviewMode(true);
        s.setUseWideViewPort(true);
        s.setSupportZoom(false);
        s.setBuiltInZoomControls(false);
        s.setUserAgentString(s.getUserAgentString() + " ApexLineApp/" + BuildInfo.VERSION);
        web.setOverScrollMode(View.OVER_SCROLL_NEVER);
        web.setVerticalScrollBarEnabled(false);
        web.setHorizontalScrollBarEnabled(false);

        web.setWebViewClient(new WebViewClient() {
            @Override
            public boolean shouldOverrideUrlLoading(WebView view, String url) {
                Uri u = Uri.parse(url);
                String scheme = u.getScheme() == null ? "" : u.getScheme();
                if (scheme.equals("file")) return false;
                if ((scheme.equals("https") || scheme.equals("http")) && GAME_HOST.equals(u.getHost())) return false;
                // anything else (GitHub page, licence, links in the credits) opens in the browser
                try {
                    startActivity(new Intent(Intent.ACTION_VIEW, u));
                } catch (ActivityNotFoundException e) {
                    // no app can open it: ignore
                }
                return true;
            }

            @Override
            public void onReceivedError(WebView view, WebResourceRequest req, WebResourceError err) {
                if (req.isForMainFrame() && !usingOffline) {
                    usingOffline = true;
                    view.loadUrl(OFFLINE_URL);
                }
            }
        });

        if (state != null) web.restoreState(state);
        else web.loadUrl(GAME_URL);
        registerBackHandler();
    }

    /** Draw behind a camera notch; the notch area itself is then kept black by keepClearOfCutout. */
    private void allowCutoutArea(Window w) {
        if (Build.VERSION.SDK_INT < 28) return;
        try {
            WindowManager.LayoutParams lp = w.getAttributes();
            lp.getClass().getField("layoutInDisplayCutoutMode").setInt(lp, 1); // SHORT_EDGES
            w.setAttributes(lp);
        } catch (Exception ignored) {
        }
    }

    /** Pad the game away from camera notches and rounded cut-outs so the HUD is never hidden. */
    private void keepClearOfCutout() {
        if (Build.VERSION.SDK_INT < 28) return;
        root.setOnApplyWindowInsetsListener(new View.OnApplyWindowInsetsListener() {
            @Override
            public WindowInsets onApplyWindowInsets(View v, WindowInsets insets) {
                int l = 0, t = 0, r = 0, b = 0;
                try {
                    Object cut = insets.getClass().getMethod("getDisplayCutout").invoke(insets);
                    if (cut != null) {
                        Class<?> c = cut.getClass();
                        l = (Integer) c.getMethod("getSafeInsetLeft").invoke(cut);
                        t = (Integer) c.getMethod("getSafeInsetTop").invoke(cut);
                        r = (Integer) c.getMethod("getSafeInsetRight").invoke(cut);
                        b = (Integer) c.getMethod("getSafeInsetBottom").invoke(cut);
                    }
                } catch (Exception ignored) {
                }
                v.setPadding(l, t, r, b);
                return insets;
            }
        });
    }

    @Override
    public void onWindowFocusChanged(boolean hasFocus) {
        super.onWindowFocusChanged(hasFocus);
        if (hasFocus) hideSystemBars();
    }

    @SuppressWarnings("deprecation")
    private void hideSystemBars() {
        Window w = getWindow();
        if (Build.VERSION.SDK_INT >= 30) {
            try {
                Object ctl = w.getClass().getMethod("getInsetsController").invoke(w);
                Class<?> typeCls = Class.forName("android.view.WindowInsets$Type");
                int bars = (Integer) typeCls.getMethod("systemBars").invoke(null);
                Class<?> ctlCls = Class.forName("android.view.WindowInsetsController");
                ctlCls.getMethod("setSystemBarsBehavior", int.class).invoke(ctl, 2); // show briefly on swipe
                ctlCls.getMethod("hide", int.class).invoke(ctl, bars);
                return;
            } catch (Exception ignored) {
            }
        }
        w.getDecorView().setSystemUiVisibility(View.SYSTEM_UI_FLAG_IMMERSIVE_STICKY
                | View.SYSTEM_UI_FLAG_FULLSCREEN | View.SYSTEM_UI_FLAG_HIDE_NAVIGATION
                | View.SYSTEM_UI_FLAG_LAYOUT_STABLE | View.SYSTEM_UI_FLAG_LAYOUT_FULLSCREEN
                | View.SYSTEM_UI_FLAG_LAYOUT_HIDE_NAVIGATION);
    }

    /** Back pauses the race; at the menu, pressing back twice closes the app. */
    private void handleBack() {
        web.evaluateJavascript("window.apexBack?apexBack():'exit'", new ValueCallback<String>() {
            @Override
            public void onReceiveValue(String v) {
                if (v != null && v.contains("paused")) return;
                long now = System.currentTimeMillis();
                if (now - lastBack < 2000) {
                    finish();
                } else {
                    lastBack = now;
                    Toast.makeText(MainActivity.this, "Press back again to exit", Toast.LENGTH_SHORT).show();
                }
            }
        });
    }

    @Override
    @SuppressWarnings("deprecation")
    public void onBackPressed() {
        handleBack();
    }

    /** Android 13+ delivers back through OnBackInvokedDispatcher; register through reflection. */
    private void registerBackHandler() {
        if (Build.VERSION.SDK_INT < 33) return;
        try {
            Class<?> cbCls = Class.forName("android.window.OnBackInvokedCallback");
            backCallback = Proxy.newProxyInstance(getClassLoader(), new Class<?>[]{cbCls}, new InvocationHandler() {
                @Override
                public Object invoke(Object proxy, Method m, Object[] args) {
                    String n = m.getName();
                    if (n.equals("onBackInvoked")) {
                        handleBack();
                        return null;
                    }
                    if (n.equals("hashCode")) return System.identityHashCode(proxy);
                    if (n.equals("equals")) return proxy == args[0];
                    if (n.equals("toString")) return "ApexBack";
                    return null;
                }
            });
            Object disp = getClass().getMethod("getOnBackInvokedDispatcher").invoke(this);
            Class<?> dCls = Class.forName("android.window.OnBackInvokedDispatcher");
            dCls.getMethod("registerOnBackInvokedCallback", int.class, cbCls).invoke(disp, 0, backCallback);
        } catch (Exception ignored) {
        }
    }

    @Override
    protected void onPause() {
        // pause the race when the player leaves the app
        web.evaluateJavascript("try{window.apexBack&&apexBack()}catch(e){}", null);
        web.onPause();
        super.onPause();
    }

    @Override
    protected void onResume() {
        super.onResume();
        web.onResume();
        hideSystemBars();
    }

    @Override
    protected void onSaveInstanceState(Bundle out) {
        super.onSaveInstanceState(out);
        web.saveState(out);
    }

    @Override
    protected void onDestroy() {
        if (web != null) {
            root.removeView(web);
            web.destroy();
        }
        super.onDestroy();
    }
}
