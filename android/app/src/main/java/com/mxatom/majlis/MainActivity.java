package com.mxatom.majlis;

import android.app.Activity;
import android.Manifest;
import android.content.pm.PackageManager;
import android.webkit.PermissionRequest;
import android.os.Build;
import android.app.KeyguardManager;
import android.content.ActivityNotFoundException;
import android.content.Context;
import android.content.Intent;
import android.net.Uri;
import android.os.Bundle;
import android.speech.tts.TextToSpeech;
import android.webkit.JavascriptInterface;
import android.webkit.ValueCallback;
import android.webkit.WebChromeClient;
import android.webkit.WebResourceRequest;
import android.webkit.WebResourceResponse;
import android.webkit.WebSettings;
import android.webkit.WebView;
import android.webkit.WebViewClient;
import android.widget.Toast;
import androidx.webkit.WebViewAssetLoader;
import java.util.Locale;

/**
 * Offline-first trusted-asset Android wrapper. Owner demo is protected by
 * device credentials but is NOT authentication to a remote admin server.
 */
public final class MainActivity extends Activity {
    private static final int REQUEST_FILE = 6400;
    private static final int REQUEST_OWNER = 6401;
    private static final int REQUEST_CAMERA = 6402;
    private PermissionRequest pendingCameraRequest;
    private static final String LOCAL_ORIGIN = "https://appassets.androidplatform.net/";
    private WebView web;
    private ValueCallback<Uri[]> chooserCallback;
    private TextToSpeech speaker;
    private boolean readyToSpeak = false;
    private boolean ownerSession = false;

    @Override public void onCreate(Bundle state) {
        super.onCreate(state);
        getWindow().setStatusBarColor(0xff0c201c);
        getWindow().setNavigationBarColor(0xff0c201c);
        final WebViewAssetLoader assets = new WebViewAssetLoader.Builder()
            .addPathHandler("/assets/", new WebViewAssetLoader.AssetsPathHandler(this))
            .build();
        web = new WebView(this);
        setContentView(web);
        WebSettings settings = web.getSettings();
        settings.setJavaScriptEnabled(true);
        settings.setDomStorageEnabled(true);
        settings.setAllowFileAccess(false);
        settings.setAllowContentAccess(true);
        settings.setAllowFileAccessFromFileURLs(false);
        settings.setAllowUniversalAccessFromFileURLs(false);
        settings.setMixedContentMode(WebSettings.MIXED_CONTENT_NEVER_ALLOW);
        settings.setMediaPlaybackRequiresUserGesture(true);
        web.setWebViewClient(new WebViewClient() {
            @Override public WebResourceResponse shouldInterceptRequest(WebView view, WebResourceRequest request) {
                return assets.shouldInterceptRequest(request.getUrl());
            }
            @Override public boolean shouldOverrideUrlLoading(WebView view, WebResourceRequest request) {
                Uri target = request.getUrl();
                if ("https".equals(target.getScheme()) && "appassets.androidplatform.net".equals(target.getHost())) {
                    return false;
                }
                if ("https".equals(target.getScheme()) || "http".equals(target.getScheme())) {
                    openBrowser(target.toString());
                }
                return true;
            }
        });
        web.setWebChromeClient(new WebChromeClient() {
            @Override public void onPermissionRequest(PermissionRequest req) {
                runOnUiThread(() -> {
                    // Only bundled first-party React UI can use the local camera.
                    if (!LOCAL_ORIGIN.substring(0, LOCAL_ORIGIN.length() - 1)
                          .equals(req.getOrigin().toString())
                         || req.getResources().length != 1
                         || !PermissionRequest.RESOURCE_VIDEO_CAPTURE.equals(req.getResources()[0])) {
                        req.deny();
                        return;
                    }
                    if (checkSelfPermission(Manifest.permission.CAMERA) == PackageManager.PERMISSION_GRANTED) {
                        req.grant(new String[]{PermissionRequest.RESOURCE_VIDEO_CAPTURE});
                    } else {
                        if (pendingCameraRequest != null) pendingCameraRequest.deny();
                        pendingCameraRequest = req;
                        requestPermissions(new String[]{Manifest.permission.CAMERA}, REQUEST_CAMERA);
                    }
                });
            }
            @Override public boolean onShowFileChooser(WebView view, ValueCallback<Uri[]> callback,
                                                     FileChooserParams fileParams) {
                if (chooserCallback != null) chooserCallback.onReceiveValue(null);
                chooserCallback = callback;
                Intent i = new Intent(Intent.ACTION_OPEN_DOCUMENT);
                i.addCategory(Intent.CATEGORY_OPENABLE);
                i.setType("*/*");
                i.addFlags(Intent.FLAG_GRANT_READ_URI_PERMISSION);
                try {
                    startActivityForResult(i, REQUEST_FILE);
                } catch (ActivityNotFoundException ex) {
                    chooserCallback.onReceiveValue(null);
                    chooserCallback = null;
                    Toast.makeText(MainActivity.this, "File picker unavailable", Toast.LENGTH_SHORT).show();
                }
                return true;
            }
        });
        web.addJavascriptInterface(new TrustedBridge(), "MXAndroid");
        speaker = new TextToSpeech(this, result -> readyToSpeak = result == TextToSpeech.SUCCESS);
        web.loadUrl(LOCAL_ORIGIN + "assets/www/index.html");
    }

    private void runJs(String source) {
        runOnUiThread(() -> { if (web != null) web.evaluateJavascript(source, null); });
    }

    private void openBrowser(String url) {
        Uri uri = Uri.parse(url);
        if (!"https".equals(uri.getScheme()) && !"http".equals(uri.getScheme())) return;
        try {
            Intent intent = new Intent(Intent.ACTION_VIEW, uri);
            startActivity(intent);
        } catch (ActivityNotFoundException e) {
            Toast.makeText(this, "No browser installed", Toast.LENGTH_SHORT).show();
        }
    }

    private final class TrustedBridge {
        @JavascriptInterface public void speak(String content, String language) {
            if (!readyToSpeak || speaker == null) return;
            if (content == null || content.length() > 3000) return;
            final String text = content;
            runOnUiThread(() -> {
                if ("ar".equals(language)) speaker.setLanguage(new Locale("ar"));
                else if ("bn".equals(language)) speaker.setLanguage(new Locale("bn"));
                else speaker.setLanguage(Locale.US);
                speaker.speak(text, TextToSpeech.QUEUE_FLUSH, null, "mx-lesson");
            });
        }
        @JavascriptInterface public void stopSpeech() {
            runOnUiThread(() -> { if (speaker != null) speaker.stop(); });
        }
        @JavascriptInterface public void share(String content) {
            if (content == null || content.length() > 10000) return;
            final String text = content;
            runOnUiThread(() -> {
                Intent i = new Intent(Intent.ACTION_SEND);
                i.setType("text/plain");
                i.putExtra(Intent.EXTRA_TEXT, text);
                startActivity(Intent.createChooser(i, "MX ATOM শেয়ার"));
            });
        }
        @JavascriptInterface public void requestOwner() {
            runOnUiThread(() -> {
                KeyguardManager km = (KeyguardManager) getSystemService(Context.KEYGUARD_SERVICE);
                if (km == null || !km.isDeviceSecure()) {
                    Toast.makeText(MainActivity.this, "Set an Android screen lock to enable owner demo", Toast.LENGTH_LONG).show();
                    runJs("window.mxOwnerFailed && window.mxOwnerFailed()");
                    return;
                }
                Intent intent = km.createConfirmDeviceCredentialIntent("MX ATOM Owner Demo", "Confirm this device credential");
                if (intent != null) startActivityForResult(intent, REQUEST_OWNER);
                else runJs("window.mxOwnerFailed && window.mxOwnerFailed()");
            });
        }
        @JavascriptInterface public void openExternal(String url) {
            if (url == null || url.length() > 2048) return;
            runOnUiThread(() -> openBrowser(url));
        }
    }

    @Override public void onRequestPermissionsResult(int requestCode, String[] permissions, int[] grantResults) {
        super.onRequestPermissionsResult(requestCode,permissions,grantResults);
        if (requestCode == REQUEST_CAMERA && pendingCameraRequest != null) {
            PermissionRequest request = pendingCameraRequest;
            pendingCameraRequest = null;
            if (grantResults.length > 0 && grantResults[0] == PackageManager.PERMISSION_GRANTED) {
                request.grant(new String[]{PermissionRequest.RESOURCE_VIDEO_CAPTURE});
            } else {
                request.deny();
            }
        }
    }

    @Override protected void onActivityResult(int requestCode, int resultCode, Intent data) {
        super.onActivityResult(requestCode,resultCode,data);
        if (requestCode == REQUEST_FILE) {
            if (chooserCallback != null) {
                Uri[] selected = (resultCode == RESULT_OK && data != null && data.getData() != null)
                    ? new Uri[]{data.getData()} : null;
                chooserCallback.onReceiveValue(selected);
                chooserCallback = null;
            }
        } else if (requestCode == REQUEST_OWNER) {
            ownerSession = resultCode == RESULT_OK;
            runJs(ownerSession ? "window.mxOwnerReady && window.mxOwnerReady()" :
                                "window.mxOwnerFailed && window.mxOwnerFailed()");
        }
    }
    @Override protected void onPause() {
        super.onPause();
        ownerSession = false;
        runJs("window.mxOwnerLocked && window.mxOwnerLocked()");
        if (speaker != null) speaker.stop();
    }
    @Override public void onBackPressed() {
        if (web != null && web.canGoBack()) web.goBack();
        else super.onBackPressed();
    }
    @Override protected void onDestroy() {
        if (pendingCameraRequest != null) { pendingCameraRequest.deny(); pendingCameraRequest = null; }
        if (speaker != null) { speaker.stop(); speaker.shutdown(); speaker = null; }
        if (web != null) { web.removeJavascriptInterface("MXAndroid"); web.destroy(); web = null; }
        super.onDestroy();
    }
}
