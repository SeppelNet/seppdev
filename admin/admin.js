/* Admin-Bereich: Inhalte liegen verschlüsselt (AES-GCM) im Repo. Der Schlüssel entsteht aus Benutzername und Passwort. */
(function () {
  var SALT = 'seppdev-admin-v1', ITER = 250000;
  var enc = new TextEncoder(), dec = new TextDecoder();
  function b64(buf) { var s = ''; new Uint8Array(buf).forEach(function (c) { s += String.fromCharCode(c); }); return btoa(s); }
  function unb64(str) { var s = atob(str), a = new Uint8Array(s.length); for (var i = 0; i < s.length; i++) a[i] = s.charCodeAt(i); return a; }
  function deriveRaw(user, pw) {
    return crypto.subtle.importKey('raw', enc.encode(user + ':' + pw), 'PBKDF2', false, ['deriveBits']).then(function (k) {
      return crypto.subtle.deriveBits({ name: 'PBKDF2', salt: enc.encode(SALT), iterations: ITER, hash: 'SHA-256' }, k, 256);
    });
  }
  function aesKey(raw) { return crypto.subtle.importKey('raw', raw, 'AES-GCM', false, ['decrypt']); }
  function decryptFile(url, rawB64) {
    return Promise.all([fetch(url, { cache: 'no-cache' }).then(function (r) { if (!r.ok) throw new Error('404'); return r.text(); }), aesKey(unb64(rawB64))]).then(function (x) {
      var data = unb64(x[0].trim());
      return crypto.subtle.decrypt({ name: 'AES-GCM', iv: data.slice(0, 12) }, x[1], data.slice(12));
    }).then(function (buf) { return dec.decode(buf); });
  }
  window.SDAdmin = {
    login: function (user, pw) {
      return deriveRaw(user, pw).then(function (raw) {
        var r = b64(raw);
        return decryptFile('menu.enc', r).then(function (txt) {
          try { sessionStorage.setItem('sd-admin', r); } catch (e) {}
          return JSON.parse(txt);
        });
      });
    },
    key: function () { try { return sessionStorage.getItem('sd-admin'); } catch (e) { return null; } },
    menu: function () { var k = this.key(); return k ? decryptFile('menu.enc', k).then(JSON.parse) : Promise.reject(new Error('kein Login')); },
    page: function (name) { var k = this.key(); return k ? decryptFile(name + '.enc', k) : Promise.reject(new Error('kein Login')); },
    logout: function () { try { sessionStorage.removeItem('sd-admin'); } catch (e) {} }
  };
})();
