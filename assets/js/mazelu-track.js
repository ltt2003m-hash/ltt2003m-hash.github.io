/**
 * MAZELU Heat Exchange — First-Party Cross-Site Event Tracking (GitHub Hub)
 * Non-blocking, zero-PII, silent-failure event beacon to https://www.wxjnhr.com/api/track
 */
(function initMazeluHubTracking() {
  "use strict";

  var globalObj = typeof window !== "undefined" ? window : globalThis;
  if (!globalObj || globalObj.__mazeluTrackInitialized__) {
    return;
  }
  globalObj.__mazeluTrackInitialized__ = true;

  var TRACK_ENDPOINT = "https://www.wxjnhr.com/api/track";
  var ASSET_EXT_RE = /\.(dxf|stl|scad|xlsx|pdf)$/i;

  function detectPageType(pathname) {
    var p = (pathname || "/").toLowerCase();
    if (p === "/" || p === "/index.html") return "hub_home";
    if (p === "/zh-industrial-coil-engineering-hub.html") return "hub_zh";
    if (
      p === "/dn25-dn300-five-standard-flange-chart.html" ||
      p === "/heat-exchanger-quote-weight-audit.html" ||
      p === "/flue-gas-acid-dew-point-nd-steel-calculator.html"
    ) {
      return "hub_calculator";
    }
    if (p.indexOf("/guides/") === 0) return "guides";
    if (p.indexOf("/industries/") === 0) return "industries";
    if (p.indexOf("/coils/") === 0) return "coils";
    if (p.indexOf("/tubes/") === 0) return "tubes";
    if (p.indexOf("/troubleshoot/") === 0) return "troubleshoot";
    if (p.indexOf("/flanges/") === 0) return "flanges";
    if (p.indexOf("/i18n/") === 0) {
      var parts = p.split("/");
      return parts.length >= 3 && parts[2] && parts[2] !== "index.html"
        ? "i18n_" + parts[2]
        : "i18n";
    }
    if (p.indexOf("/solutions/") === 0) return "solutions";
    if (p.indexOf("/downloads/") === 0) return "downloads";
    return "hub_guide";
  }

  function safeReferrerHost() {
    try {
      if (typeof document !== "undefined" && document.referrer) {
        return new URL(document.referrer).hostname || "";
      }
    } catch (_err) {
      // Ignore malformed referrer
    }
    return "";
  }

  function sendEvent(eventName, extra) {
    try {
      if (!eventName) return;
      var pathname =
        typeof location !== "undefined" && location.pathname
          ? location.pathname
          : "/";
      var lang =
        typeof document !== "undefined" &&
        document.documentElement &&
        document.documentElement.lang
          ? String(document.documentElement.lang).slice(0, 16)
          : "";

      var payload = {
        event: String(eventName),
        site: "github_hub",
        path: pathname,
        page_type: detectPageType(pathname),
        lang: lang,
        ts: Date.now()
      };

      var refHost = safeReferrerHost();
      if (refHost) {
        payload.referrer_host = refHost;
      }

      if (extra && typeof extra === "object") {
        for (var key in extra) {
          if (
            Object.prototype.hasOwnProperty.call(extra, key) &&
            extra[key] !== undefined &&
            extra[key] !== null &&
            extra[key] !== ""
          ) {
            payload[key] = extra[key];
          }
        }
      }

      var body = JSON.stringify(payload);
      var sent = false;

      if (
        typeof navigator !== "undefined" &&
        typeof navigator.sendBeacon === "function" &&
        typeof Blob === "function"
      ) {
        try {
          var blob = new Blob([body], { type: "text/plain" });
          sent = navigator.sendBeacon(TRACK_ENDPOINT, blob);
        } catch (_beaconErr) {
          sent = false;
        }
      }

      if (!sent && typeof fetch === "function") {
        try {
          var req = fetch(TRACK_ENDPOINT, {
            method: "POST",
            mode: "cors",
            keepalive: true,
            credentials: "omit",
            headers: { "Content-Type": "text/plain" },
            body: body
          });
          if (req && typeof req.catch === "function") {
            req.catch(function () {});
          }
        } catch (_fetchErr) {
          // Silent failure
        }
      }
    } catch (_err) {
      // Silent failure, zero console output
    }
  }

  function safeParseUrl(rawHref) {
    try {
      var base =
        typeof location !== "undefined" && location.href
          ? location.href
          : "https://ltt2003m-hash.github.io/";
      return new URL(rawHref, base);
    } catch (_err) {
      return null;
    }
  }

  function isWechatCopyTarget(el) {
    if (!el || el.nodeType !== 1) return false;
    var attrTrack = el.getAttribute("data-track");
    if (attrTrack === "wechat_copy") return true;
    if (el.hasAttribute("data-wechat-copy")) return true;
    var idCls = ((el.id || "") + " " + (el.className || "")).toLowerCase();
    if (idCls.indexOf("wechat") !== -1 && idCls.indexOf("copy") !== -1) {
      return true;
    }
    var tag = (el.tagName || "").toLowerCase();
    if (tag === "button" || tag === "a" || el.getAttribute("role") === "button") {
      var label = (
        (el.getAttribute("aria-label") || "") +
        " " +
        (el.textContent || "")
      ).toLowerCase();
      if (label.indexOf("wechat") !== -1 || label.indexOf("微信") !== -1) {
        if (
          label.indexOf("copy") !== -1 ||
          label.indexOf("复制") !== -1 ||
          tag === "button"
        ) {
          return true;
        }
      }
    }
    return false;
  }

  function handleDocumentClick(ev) {
    try {
      var target = ev && ev.target;
      if (!target || typeof target.closest !== "function") return;

      var anchor = target.closest("a[href]");
      if (anchor) {
        var rawHref = (anchor.getAttribute("href") || "").trim();
        if (!rawHref) return;

        if (rawHref.toLowerCase().indexOf("mailto:") === 0) {
          sendEvent("mailto_click", {
            channel: "email",
            trigger_id: anchor.id || ""
          });
          return;
        }

        var parsed = safeParseUrl(rawHref);
        if (!parsed) return;

        var host = (parsed.hostname || "").toLowerCase();
        if (host === "wa.me" || host === "api.whatsapp.com") {
          sendEvent("whatsapp_click", {
            channel: "whatsapp",
            trigger_id: anchor.id || ""
          });
          return;
        }

        if (host === "wxjnhr.com" || host === "www.wxjnhr.com") {
          sendEvent("wxjnhr_click", {
            target_path: parsed.pathname || "/",
            utm_campaign: parsed.searchParams.get("utm_campaign") || ""
          });
          return;
        }

        var extMatch = (parsed.pathname || "").match(ASSET_EXT_RE);
        if (extMatch) {
          var segs = parsed.pathname.split("/");
          var assetName = segs[segs.length - 1] || "";
          sendEvent("asset_download", {
            asset_ext: extMatch[1].toLowerCase(),
            asset_name: assetName
          });
          return;
        }
      }

      var copyEl = target.closest(
        '[data-track="wechat_copy"], [data-wechat-copy], .wechat-copy, #copy-wechat, #wechat-copy, button, [role="button"]'
      );
      if (copyEl && isWechatCopyTarget(copyEl)) {
        sendEvent("wechat_copy", {
          channel: "wechat",
          trigger_id: copyEl.id || ""
        });
      }
    } catch (_err) {
      // Silent failure
    }
  }

  function handleDocumentCopy() {
    try {
      var sel = typeof window.getSelection === "function" ? window.getSelection() : null;
      if (!sel || !sel.anchorNode) return;
      var node = sel.anchorNode.nodeType === 1 ? sel.anchorNode : sel.anchorNode.parentElement;
      if (!node || typeof node.closest !== "function") return;
      var wechatWrap = node.closest("[data-wechat], [data-wechat-copy], .wechat-copy");
      if (wechatWrap) {
        sendEvent("wechat_copy", {
          channel: "wechat",
          trigger_id: wechatWrap.id || "selection_copy"
        });
      }
    } catch (_err) {
      // Silent failure
    }
  }

  function firePageView() {
    if (globalObj.__mazeluTrackPageViewSent__) return;
    globalObj.__mazeluTrackPageViewSent__ = true;
    sendEvent("page_view");
  }

  globalObj.mazeluTrack = sendEvent;

  if (typeof document !== "undefined") {
    document.addEventListener("click", handleDocumentClick, { passive: true });
    document.addEventListener("copy", handleDocumentCopy, { passive: true });
    if (document.readyState === "loading") {
      document.addEventListener("DOMContentLoaded", firePageView, { once: true });
    } else {
      firePageView();
    }
  }
})();
