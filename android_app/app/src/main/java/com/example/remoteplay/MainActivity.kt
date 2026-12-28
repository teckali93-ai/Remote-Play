package com.example.remoteplay

import android.os.Bundle
import android.webkit.WebSettings
import android.webkit.WebView
import androidx.appcompat.app.AppCompatActivity

class MainActivity : AppCompatActivity() {
    private lateinit var webView: WebView

    override fun onCreate(savedInstanceState: Bundle?) {
        super.onCreate(savedInstanceState)
        setContentView(R.layout.activity_main)

        webView = findViewById(R.id.webView)
        val settings = webView.settings
        settings.javaScriptEnabled = true
        settings.domStorageEnabled = true
        settings.setSupportZoom(false)
        settings.builtInZoomControls = false

        // TROQUE pelo IP do seu PC na rede Wi-Fi
        val hostIp = intent.getStringExtra("HOST_IP") ?: "192.168.1.100"
        webView.loadUrl("http://$hostIp:5000/")
    }
}
