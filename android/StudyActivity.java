package in.sem3study.reader;

import android.app.Activity;
import android.content.ActivityNotFoundException;
import android.content.Intent;
import android.content.res.AssetFileDescriptor;
import android.net.Uri;
import android.os.Bundle;
import android.webkit.*;
import android.widget.Toast;

import java.io.*;
import java.nio.charset.StandardCharsets;
import java.util.HashMap;
import java.util.Map;
import java.util.regex.Matcher;
import java.util.regex.Pattern;

public class StudyActivity extends Activity {
    private static final String HOST = "appassets.androidplatform.net";
    private static final String START = "https://" + HOST + "/index.html";
    private static final Pattern RANGE = Pattern.compile("bytes=(\\d*)-(\\d*)", Pattern.CASE_INSENSITIVE);
    private static final int IMPORT = 1, EXPORT = 2;
    private WebView web;
    private ValueCallback<Uri[]> importResult;
    private String exportPath, exportText;

    @Override public void onCreate(Bundle state) {
        super.onCreate(state);
        web = new WebView(this);
        web.setBackgroundColor(0xff0e1219);
        web.setOnApplyWindowInsetsListener((v, insets) -> {
            v.setPadding(insets.getSystemWindowInsetLeft(), insets.getSystemWindowInsetTop(),
                    insets.getSystemWindowInsetRight(), insets.getSystemWindowInsetBottom());
            return insets.consumeSystemWindowInsets();
        });
        if (android.os.Build.VERSION.SDK_INT >= 30) getWindow().setDecorFitsSystemWindows(false);
        setContentView(web);
        WebSettings settings = web.getSettings();
        settings.setJavaScriptEnabled(true);
        settings.setDomStorageEnabled(true);
        settings.setAllowFileAccess(false);
        settings.setAllowContentAccess(false);
        web.setWebViewClient(new WebViewClient() {
            @Override public WebResourceResponse shouldInterceptRequest(WebView view, WebResourceRequest req) {
                String path = assetPath(req.getUrl());
                if (path == null) return error(404, "Not Found");
                try {
                    if (path.endsWith(".mp3")) return recording(path, req.getRequestHeaders());
                    String type = mime(path);
                    return new WebResourceResponse(type, type.equals("application/zip") ? null : "UTF-8",
                            getAssets().open(path));
                } catch (IOException e) { return error(404, "Not Found"); }
            }
            @Override public boolean shouldOverrideUrlLoading(WebView view, WebResourceRequest req) {
                Uri url = req.getUrl();
                if (assetPath(url) != null) return false;
                if (req.isForMainFrame() && ("https".equals(url.getScheme()) || "http".equals(url.getScheme()))) {
                    try { startActivity(new Intent(Intent.ACTION_VIEW, url)); }
                    catch (ActivityNotFoundException e) { notice("No browser available for this link."); }
                }
                return true;
            }
        });
        web.setWebChromeClient(new WebChromeClient() {
            @Override public boolean onShowFileChooser(WebView view, ValueCallback<Uri[]> result, FileChooserParams params) {
                if (importResult != null) importResult.onReceiveValue(null);
                importResult = result;
                try {
                    startActivityForResult(new Intent(Intent.ACTION_OPEN_DOCUMENT)
                            .addCategory(Intent.CATEGORY_OPENABLE).setType("*/*"), IMPORT);
                } catch (ActivityNotFoundException e) { importResult.onReceiveValue(null); importResult = null; }
                return true;
            }
        });
        web.setDownloadListener((url, agent, disposition, type, size) -> {
            String path = assetPath(Uri.parse(url));
            if (path != null && (path.endsWith(".mp3") || path.endsWith(".zip"))) {
                exportPath = path;
                exportText = null;
                export(new File(path).getName(), mime(path));
            }
        });
        web.addJavascriptInterface(new Object() {
            @JavascriptInterface public void saveProgress(String json) {
                runOnUiThread(() -> {
                    exportPath = null;
                    exportText = json;
                    export("sem3-progress.json", "application/json");
                });
            }
        }, "Sem3App");
        if (state != null) {
            exportPath = state.getString("exportPath");
            exportText = state.getString("exportText");
        }
        if (state == null || web.restoreState(state) == null) web.loadUrl(START);
    }

    private static String assetPath(Uri url) {
        String path = url.getPath();
        if (!"https".equals(url.getScheme()) || !HOST.equals(url.getAuthority()) || path == null
                || !path.startsWith("/") || path.contains("..") || path.contains("\\")) return null;
        return path.length() == 1 ? "index.html" : path.substring(1);
    }

    private static String mime(String path) {
        if (path.endsWith(".html")) return "text/html";
        if (path.endsWith(".css")) return "text/css";
        if (path.endsWith(".js")) return "text/javascript";
        if (path.endsWith(".json")) return "application/json";
        if (path.endsWith(".mp3")) return "audio/mpeg";
        if (path.endsWith(".zip")) return "application/zip";
        return "application/octet-stream";
    }

    private static WebResourceResponse error(int code, String reason) {
        return new WebResourceResponse("text/plain", "UTF-8", code, reason, null, new ByteArrayInputStream(new byte[0]));
    }

    private WebResourceResponse recording(String path, Map<String, String> requestHeaders) throws IOException {
        // MP3s are stored uncompressed so Android can seek directly into the APK.
        AssetFileDescriptor asset = getAssets().openFd(path);
        long size = asset.getLength(), start = 0, end = size - 1;
        String range = "";
        for (Map.Entry<String, String> header : requestHeaders.entrySet()) {
            if ("Range".equalsIgnoreCase(header.getKey())) range = header.getValue();
        }
        Matcher match = RANGE.matcher(range);
        boolean partial = match.matches() && (!match.group(1).isEmpty() || !match.group(2).isEmpty());
        if (partial) {
            try {
                if (match.group(1).isEmpty()) start = Math.max(0, size - Long.parseLong(match.group(2)));
                else {
                    start = Long.parseLong(match.group(1));
                    if (!match.group(2).isEmpty()) end = Math.min(end, Long.parseLong(match.group(2)));
                }
            } catch (NumberFormatException e) { start = size; }
        }
        Map<String, String> headers = new HashMap<>();
        headers.put("Accept-Ranges", "bytes");
        if (start > end) {
            asset.close();
            headers.put("Content-Range", "bytes */" + size);
            return new WebResourceResponse("audio/mpeg", null, 416, "Range Not Satisfiable", headers, null);
        }
        long length = end - start + 1;
        headers.put("Content-Length", Long.toString(length));
        if (partial) headers.put("Content-Range", "bytes " + start + "-" + end + "/" + size);
        // WebView seeks the stream to the requested start itself. Limit its end
        // here so a bounded range returns exactly the requested bytes.
        AssetFileDescriptor slice = new AssetFileDescriptor(asset.getParcelFileDescriptor(), asset.getStartOffset(), end + 1);
        return new WebResourceResponse("audio/mpeg", null, partial ? 206 : 200, partial ? "Partial Content" : "OK",
                headers, slice.createInputStream());
    }

    private void export(String name, String type) {
        try { startActivityForResult(new Intent(Intent.ACTION_CREATE_DOCUMENT).addCategory(Intent.CATEGORY_OPENABLE)
                .setType(type).putExtra(Intent.EXTRA_TITLE, name), EXPORT); }
        catch (ActivityNotFoundException e) { notice("No file picker available."); }
    }

    @Override protected void onActivityResult(int request, int result, Intent data) {
        super.onActivityResult(request, result, data);
        Uri uri = result == RESULT_OK && data != null ? data.getData() : null;
        if (request == IMPORT && importResult != null) {
            importResult.onReceiveValue(uri == null ? null : new Uri[]{uri});
            importResult = null;
        }
        if (request == EXPORT && uri != null && (exportPath != null || exportText != null)) {
            String path = exportPath, text = exportText;
            new Thread(() -> {
                try (InputStream input = path != null ? getAssets().open(path) :
                            new ByteArrayInputStream(text.getBytes(StandardCharsets.UTF_8));
                     OutputStream output = getContentResolver().openOutputStream(uri, "wt")) {
                    if (output == null) throw new IOException();
                    byte[] buffer = new byte[32768];
                    int n;
                    while ((n = input.read(buffer)) != -1) output.write(buffer, 0, n);
                } catch (IOException e) { runOnUiThread(() -> notice("Could not save the file.")); }
            }).start();
        }
        if (request == EXPORT) { exportPath = null; exportText = null; }
    }

    private void notice(String text) { Toast.makeText(this, text, Toast.LENGTH_SHORT).show(); }
    @Override public void onBackPressed() {
        if (web.canGoBack()) web.goBack(); else super.onBackPressed();
    }
    @Override protected void onSaveInstanceState(Bundle state) {
        super.onSaveInstanceState(state);
        web.saveState(state);
        state.putString("exportPath", exportPath);
        state.putString("exportText", exportText);
    }
}
