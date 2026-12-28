"""Всё, что делает сайт устанавливаемым приложением (PWA)."""
from django.http import HttpResponse, JsonResponse
from django.templatetags.static import static


def manifest(request):
    def icon(name, size, purpose='any'):
        return {'src': static('icons/' + name), 'sizes': size, 'type': 'image/png', 'purpose': purpose}

    return JsonResponse({
        'id': '/',
        'name': 'FaTZaF Messenger',
        'short_name': 'FaTZaF',
        'description': 'Чаты, группы и каналы',
        'lang': 'ru',
        'start_url': '/',
        'scope': '/',
        'display': 'standalone',
        'background_color': '#f4f6fc',
        'theme_color': '#6658e8',
        'icons': [
            icon('icon-192.png', '192x192'),
            icon('icon-512.png', '512x512'),
            icon('icon-maskable.png', '512x512', 'maskable'),
        ],
    }, content_type='application/manifest+json')


SERVICE_WORKER = """
const CACHE = 'fatzaf-v1';

self.addEventListener('install', event => {
  event.waitUntil(caches.open(CACHE).then(cache => cache.add('/offline/')));
  self.skipWaiting();
});

self.addEventListener('activate', event => {
  event.waitUntil(caches.keys().then(keys =>
    Promise.all(keys.filter(key => key !== CACHE).map(key => caches.delete(key)))));
  self.clients.claim();
});

// Переписки не кэшируются. Без интернета показываем страницу-заглушку.
self.addEventListener('fetch', event => {
  if (event.request.mode === 'navigate') {
    event.respondWith(fetch(event.request).catch(() => caches.match('/offline/')));
  }
});
"""


def service_worker(request):
    response = HttpResponse(SERVICE_WORKER, content_type='application/javascript')
    response['Cache-Control'] = 'no-cache'
    return response


def offline(request):
    return HttpResponse(
        '<!doctype html><html lang="ru"><meta charset="utf-8">'
        '<meta name="viewport" content="width=device-width,initial-scale=1">'
        '<title>Нет интернета</title>'
        '<body style="font-family:sans-serif;text-align:center;padding:80px 20px">'
        '<h1>Нет интернета</h1><p>Проверьте подключение и попробуйте снова.</p>'
        '<p><a href="/">Обновить</a></p></body></html>'
    )
