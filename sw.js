/* 우리 차 어디? — 오프라인(지하주차장)에서도 화면이 열리도록 하는 최소 서비스워커 */
var CACHE = "up-parking-v3";
var ASSETS = [
  "./",
  "./index.html",
  "./manifest.webmanifest",
  "./prugio-signature.png",
  "./icon.svg",
  "./icon-192.png",
  "./icon-512.png",
  "./icon-180.png"
];

self.addEventListener("install", function (e) {
  e.waitUntil(
    caches.open(CACHE).then(function (c) {
      // 설치 시에는 브라우저 HTTP 캐시를 건너뛰고 새 파일을 받는다 (갱신 직후 묵은 로고·화면이 캐시에 들어가는 것 방지)
      return c.addAll(ASSETS.map(function (u) {
        return new Request(u, { cache: "reload" });
      }));
    }).then(function () {
      return self.skipWaiting();
    })
  );
});

self.addEventListener("activate", function (e) {
  e.waitUntil(
    caches.keys().then(function (keys) {
      return Promise.all(keys.map(function (k) {
        return k === CACHE ? null : caches.delete(k);
      }));
    }).then(function () {
      return self.clients.claim();
    })
  );
});

self.addEventListener("fetch", function (e) {
  var req = e.request;
  if (req.method !== "GET") return;

  // 화면(문서)은 항상 최신을 먼저 받고, 실패하면 캐시로 연다
  if (req.mode === "navigate") {
    e.respondWith(
      fetch(req).then(function (res) {
        var copy = res.clone();
        caches.open(CACHE).then(function (c) {
          c.put("./index.html", copy);
        });
        return res;
      }).catch(function () {
        return caches.match("./index.html").then(function (r) {
          return r || caches.match("./");
        });
      })
    );
    return;
  }

  // 아이콘·manifest 등은 캐시 우선, 없으면 네트워크
  e.respondWith(
    caches.match(req).then(function (hit) {
      return hit || fetch(req);
    })
  );
});
