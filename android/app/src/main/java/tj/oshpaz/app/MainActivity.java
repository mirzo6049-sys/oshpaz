package tj.oshpaz.app;

import android.Manifest;
import android.app.Activity;
import android.content.ActivityNotFoundException;
import android.content.Intent;
import android.content.pm.PackageManager;
import android.graphics.Bitmap;
import android.net.Uri;
import android.os.Build;
import android.os.Bundle;
import android.view.KeyEvent;
import android.view.View;
import android.view.ViewGroup;
import android.view.WindowInsets;
import android.widget.FrameLayout;
import android.webkit.CookieManager;
import android.webkit.GeolocationPermissions;
import android.webkit.ValueCallback;
import android.webkit.WebChromeClient;
import android.webkit.WebResourceError;
import android.webkit.WebResourceRequest;
import android.webkit.WebSettings;
import android.webkit.WebView;
import android.webkit.WebViewClient;

import androidx.browser.customtabs.CustomTabsIntent;

/**
 * The whole app: oshpaz.pages.dev in a WebView that belongs to the app, so it works on every Android
 * phone whatever browser is installed. Google sign-in opens in a browser tab (Google forbids it inside
 * WebViews) and comes back through the verified https://oshpaz.pages.dev app link.
 */
public class MainActivity extends Activity {
    private static final String HOME = "https://oshpaz.pages.dev/?source=app";
    private static final String HOST = "oshpaz.pages.dev";
    private static final int FILE_REQ = 41;
    private static final int GEO_REQ = 42;

    private WebView web;
    private ValueCallback<Uri[]> fileCb;
    private GeolocationPermissions.Callback geoCb;
    private String geoOrigin;

    @Override
    protected void onCreate(Bundle state) {
        super.onCreate(state);
        web = new WebView(this);
        web.setBackgroundColor(0xFFFFFFFF);
        FrameLayout root = new FrameLayout(this);
        root.setBackgroundColor(0xFFFFFFFF);
        root.addView(web, new FrameLayout.LayoutParams(ViewGroup.LayoutParams.MATCH_PARENT, ViewGroup.LayoutParams.MATCH_PARENT));
        setContentView(root);
        if (Build.VERSION.SDK_INT >= 35) {
            // Android 15+ draws apps edge to edge: keep the page clear of the status bar, the navigation bar,
            // the camera cutout and the keyboard (adjustResize no longer shrinks the window there)
            root.setOnApplyWindowInsetsListener((v, ins) -> {
                android.graphics.Insets b = ins.getInsets(WindowInsets.Type.systemBars() | WindowInsets.Type.displayCutout());
                android.graphics.Insets k = ins.getInsets(WindowInsets.Type.ime());
                v.setPadding(b.left, b.top, b.right, Math.max(b.bottom, k.bottom));
                return WindowInsets.CONSUMED;
            });
        }

        WebSettings s = web.getSettings();
        s.setJavaScriptEnabled(true);
        s.setDomStorageEnabled(true);
        s.setDatabaseEnabled(true);
        s.setLoadWithOverviewMode(true);
        s.setUseWideViewPort(true);
        s.setMediaPlaybackRequiresUserGesture(true);
        s.setMixedContentMode(WebSettings.MIXED_CONTENT_NEVER_ALLOW);
        s.setAllowFileAccess(false);
        s.setAllowContentAccess(true);
        s.setUserAgentString(s.getUserAgentString() + " OshpazApp/3");
        CookieManager.getInstance().setAcceptCookie(true);
        CookieManager.getInstance().setAcceptThirdPartyCookies(web, true);

        web.setWebViewClient(new WebViewClient() {
            @Override
            public boolean shouldOverrideUrlLoading(WebView v, WebResourceRequest r) {
                // frames inside the page (bot check, maps, video) always load in place
                if (!r.isForMainFrame()) return false;
                return route(r.getUrl());
            }

            @Override
            public void doUpdateVisitedHistory(WebView v, String url, boolean reload) {
                syncBack();
            }

            @Override
            @SuppressWarnings("deprecation")
            public boolean shouldOverrideUrlLoading(WebView v, String url) {
                return route(Uri.parse(url));
            }

            @Override
            public void onReceivedError(WebView v, WebResourceRequest r, WebResourceError e) {
                if (Build.VERSION.SDK_INT >= 23 && r.isForMainFrame()) offline();
            }

            @Override
            @SuppressWarnings("deprecation")
            public void onReceivedError(WebView v, int code, String desc, String url) {
                if (Build.VERSION.SDK_INT < 23) offline();
            }
        });

        web.setWebChromeClient(new WebChromeClient() {
            /** "I am on my way" and the address pin: only our own site may ask, the phone asks its owner */
            @Override
            public void onGeolocationPermissionsShowPrompt(String origin, GeolocationPermissions.Callback cb) {
                Uri o = Uri.parse(origin == null ? "" : origin);
                if (!"https".equals(o.getScheme()) || !HOST.equals(o.getHost())) {
                    cb.invoke(origin, false, false);
                    return;
                }
                if (geoOk()) {
                    cb.invoke(origin, true, false);
                    return;
                }
                if (geoCb != null) geoCb.invoke(geoOrigin, false, false);
                geoCb = cb;
                geoOrigin = origin;
                requestPermissions(new String[]{Manifest.permission.ACCESS_FINE_LOCATION, Manifest.permission.ACCESS_COARSE_LOCATION}, GEO_REQ);
            }

            @Override
            public void onGeolocationPermissionsHidePrompt() {
                geoCb = null;
            }

            @Override
            public boolean onShowFileChooser(WebView v, ValueCallback<Uri[]> cb, FileChooserParams p) {
                if (fileCb != null) fileCb.onReceiveValue(null);
                fileCb = cb;
                Intent i;
                try {
                    i = p.createIntent();
                } catch (Exception e) {
                    i = new Intent(Intent.ACTION_GET_CONTENT);
                    i.setType("image/*");
                }
                i.addCategory(Intent.CATEGORY_OPENABLE);
                try {
                    startActivityForResult(Intent.createChooser(i, null), FILE_REQ);
                } catch (ActivityNotFoundException e) {
                    fileCb = null;
                    return false;
                }
                return true;
            }
        });

        if (state != null) web.restoreState(state);
        if (state == null || web.getUrl() == null) open(getIntent());
    }

    private boolean geoOk() {
        return Build.VERSION.SDK_INT < 23
                || checkSelfPermission(Manifest.permission.ACCESS_FINE_LOCATION) == PackageManager.PERMISSION_GRANTED
                || checkSelfPermission(Manifest.permission.ACCESS_COARSE_LOCATION) == PackageManager.PERMISSION_GRANTED;
    }

    @Override
    public void onRequestPermissionsResult(int req, String[] names, int[] res) {
        if (req == GEO_REQ) {
            GeolocationPermissions.Callback cb = geoCb;
            geoCb = null;
            if (cb != null) cb.invoke(geoOrigin, geoOk(), false);
            return;
        }
        super.onRequestPermissionsResult(req, names, res);
    }

    /** true = handled outside the WebView */
    private boolean route(Uri u) {
        String scheme = u.getScheme() == null ? "" : u.getScheme().toLowerCase();
        String host = u.getHost() == null ? "" : u.getHost().toLowerCase();
        if (scheme.equals("https") && (host.equals(HOST) || host.endsWith(".supabase.co"))) return false;
        if (scheme.equals("http") || scheme.equals("https")) {
            // Google sign-in and every other site: a browser tab (Custom Tab when available)
            try {
                new CustomTabsIntent.Builder().setShowTitle(true).build().launchUrl(this, u);
            } catch (Exception e) {
                external(u);
            }
            return true;
        }
        if (scheme.equals("intent")) {
            try {
                Intent i = Intent.parseUri(u.toString(), Intent.URI_INTENT_SCHEME);
                i.addCategory(Intent.CATEGORY_BROWSABLE);
                i.setComponent(null);
                i.setSelector(null);
                startActivity(i);
            } catch (Exception e) {
                // no app for it: ignore
            }
            return true;
        }
        external(u); // tel:, mailto:, tg:, whatsapp: ...
        return true;
    }

    private void external(Uri u) {
        try {
            startActivity(new Intent(Intent.ACTION_VIEW, u));
        } catch (Exception e) {
            // nothing can open it
        }
    }

    private void open(Intent in) {
        Uri d = in == null ? null : in.getData();
        if (d != null && "https".equals(d.getScheme()) && HOST.equals(d.getHost())) web.loadUrl(d.toString());
        else web.loadUrl(HOME);
    }

    private void offline() {
        String html = "<!doctype html><meta name=viewport content='width=device-width,initial-scale=1'>"
                + "<body style='margin:0;font-family:sans-serif;background:#fff;color:#17120f;display:flex;"
                + "align-items:center;justify-content:center;height:100vh;text-align:center'><div style='padding:24px'>"
                + "<h2 style='margin:0 0 8px'>Нет интернета</h2><p style='margin:0 0 20px;color:#665d55'>"
                + "Интернет нест · No internet connection</p>"
                + "<a href='" + HOME + "' style='display:inline-block;padding:14px 28px;border-radius:999px;"
                + "background:#ffb612;color:#17120f;text-decoration:none;font-weight:700'>Повторить</a></div>";
        web.loadDataWithBaseURL("https://" + HOST + "/", html, "text/html", "utf-8", null);
    }

    @Override
    protected void onNewIntent(Intent intent) {
        super.onNewIntent(intent);
        setIntent(intent);
        if (intent.getData() != null) open(intent); // back from Google sign-in or a shared link
    }

    @Override
    protected void onActivityResult(int req, int res, Intent data) {
        if (req == FILE_REQ) {
            if (fileCb != null) fileCb.onReceiveValue(WebChromeClient.FileChooserParams.parseResult(res, data));
            fileCb = null;
            return;
        }
        super.onActivityResult(req, res, data);
    }

    /** Android 13+ back gesture: step back inside the app while there is page history, otherwise leave as usual */
    private Object backCb;
    private boolean backOn;

    private void syncBack() {
        if (Build.VERSION.SDK_INT < 33 || web == null) return;
        boolean want = web.canGoBack();
        if (want == backOn) return;
        if (backCb == null) {
            backCb = (android.window.OnBackInvokedCallback) () -> {
                if (web != null && web.canGoBack()) web.goBack();
                syncBack();
            };
        }
        if (want) getOnBackInvokedDispatcher().registerOnBackInvokedCallback(
                android.window.OnBackInvokedDispatcher.PRIORITY_DEFAULT, (android.window.OnBackInvokedCallback) backCb);
        else getOnBackInvokedDispatcher().unregisterOnBackInvokedCallback((android.window.OnBackInvokedCallback) backCb);
        backOn = want;
    }

    @Override
    public boolean onKeyDown(int code, KeyEvent e) {
        if (code == KeyEvent.KEYCODE_BACK && web != null && web.canGoBack()) {
            web.goBack();
            return true;
        }
        return super.onKeyDown(code, e);
    }

    @Override
    protected void onSaveInstanceState(Bundle out) {
        super.onSaveInstanceState(out);
        if (web != null) web.saveState(out);
    }

    @Override
    protected void onPause() {
        super.onPause();
        CookieManager.getInstance().flush();
        if (web != null) web.onPause();
    }

    @Override
    protected void onResume() {
        super.onResume();
        if (web != null) web.onResume();
    }

    @Override
    protected void onDestroy() {
        if (web != null) {
            web.setVisibility(View.GONE);
            web.destroy();
        }
        super.onDestroy();
    }
}
