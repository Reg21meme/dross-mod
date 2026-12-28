/*
 * Dross talk-screen designs: a small stand-in for the design canvas's runtime, so each design runs as a plain web page
 * in any browser (tools/talk_screen/build_site.py copies it next to the designs).
 *
 * It understands what the designs use: <x-dc> with its <helmet> (fonts and styles), {{ holes }} in text and attributes,
 * <sc-if value>, <sc-for list as>, on* handlers bound to functions, and a `class Component extends DCLogic` with
 * state, setState and renderVals(). Every setState draws the screen again from the template.
 */
(function () {
  'use strict';
  var hide = document.createElement('style');
  hide.textContent = 'x-dc{display:none}';
  document.documentElement.appendChild(hide);

  class DCLogic {
    constructor(props) { this.props = props || {}; this.state = {}; }
    setState(update) {
      var patch = typeof update === 'function' ? update(this.state, this.props) : update;
      this.state = Object.assign({}, this.state, patch);
      if (this.__render) this.__render();
    }
    forceUpdate() { if (this.__render) this.__render(); }
  }
  window.DCLogic = DCLogic;

  var WHOLE = /^\s*\{\{\s*([^{}]+?)\s*\}\}\s*$/;
  var ANY = /\{\{\s*([^{}]+?)\s*\}\}/g;
  var RENAMED = { classname: 'class', htmlfor: 'for' };

  function lookup(scope, path) {
    if (path === 'true') return true;
    if (path === 'false') return false;
    if (path === 'null') return null;
    if (/^-?\d+(\.\d+)?$/.test(path)) return Number(path);
    var quoted = path.match(/^(['"])(.*)\1$/);
    if (quoted) return quoted[2];
    var value = scope;
    var parts = path.split('.');
    for (var i = 0; i < parts.length; i++) {
      if (value == null) return undefined;
      value = value[parts[i]];
    }
    return value;
  }

  function asText(value) { return value == null || value === false ? '' : String(value); }

  function fill(text, scope) { return text.replace(ANY, function (_, path) { return asText(lookup(scope, path)); }); }

  function render(nodes, scope, out) {
    for (var n = 0; n < nodes.length; n++) {
      var node = nodes[n];
      if (node.nodeType === 3) { out.push(document.createTextNode(fill(node.data, scope))); continue; }
      if (node.nodeType !== 1) continue;
      var tag = node.localName;
      if (tag === 'sc-if') {
        var cond = (node.getAttribute('value') || '').match(WHOLE);
        if (cond && lookup(scope, cond[1])) render(node.childNodes, scope, out);
        continue;
      }
      if (tag === 'sc-for') {
        var listPath = (node.getAttribute('list') || '').match(WHOLE);
        var list = listPath ? lookup(scope, listPath[1]) : null;
        var as = node.getAttribute('as') || 'item';
        if (Array.isArray(list)) {
          for (var k = 0; k < list.length; k++) {
            var inner = Object.assign({}, scope);
            inner[as] = list[k];
            inner.$index = k;
            render(node.childNodes, inner, out);
          }
        }
        continue;
      }
      if (tag === 'helmet' || tag === 'dc-import') continue;
      var el = document.createElementNS(node.namespaceURI, tag);
      var attrs = node.attributes;
      for (var a = 0; a < attrs.length; a++) {
        var name = RENAMED[attrs[a].name] || attrs[a].name;
        var raw = attrs[a].value;
        if (name.indexOf('hint-') === 0) continue;
        var whole = raw.match(WHOLE);
        if (whole) {
          var value = lookup(scope, whole[1]);
          if (name.length > 2 && name.indexOf('on') === 0) {
            if (typeof value === 'function') el.addEventListener(name.slice(2).toLowerCase(), value);
            continue;
          }
          if (value === false || value == null) continue;
          el.setAttribute(name, value === true ? '' : String(value));
        } else if (name.length > 2 && name.indexOf('on') === 0) {
          continue; // never run inline handler code
        } else {
          el.setAttribute(name, raw.indexOf('{{') >= 0 ? fill(raw, scope) : raw);
        }
      }
      var kids = [];
      render(node.childNodes, scope, kids);
      for (var c = 0; c < kids.length; c++) el.appendChild(kids[c]);
      out.push(el);
    }
  }

  function boot() {
    var host = document.querySelector('x-dc');
    if (!host) return;
    var helmet = host.querySelector('helmet');
    if (helmet) Array.prototype.slice.call(helmet.children).forEach(function (n) { document.head.appendChild(n); });
    var template = Array.prototype.filter.call(host.childNodes, function (n) { return n.localName !== 'helmet'; });
    var script = document.querySelector('script[type="text/x-dc"]');
    var props = {};
    var Component;
    if (script) {
      try {
        var spec = JSON.parse(script.getAttribute('data-props') || '{}');
        Object.keys(spec).forEach(function (k) {
          if (k.charAt(0) !== '$' && spec[k] && 'default' in spec[k]) props[k] = spec[k]['default'];
        });
      } catch (e) { console.error('data-props', e); }
      Component = new Function('DCLogic', script.textContent + '\n;return Component;')(DCLogic);
    } else {
      Component = class extends DCLogic { renderVals() { return {}; } };
    }
    var comp = new Component(props);
    if (!comp.state) comp.state = {};
    var root = document.createElement('div');
    root.className = 'dc-root';
    host.parentNode.insertBefore(root, host);
    host.parentNode.removeChild(host);
    comp.__render = function () {
      var out = [];
      render(template, comp.renderVals() || {}, out);
      while (root.firstChild) root.removeChild(root.firstChild);
      for (var i = 0; i < out.length; i++) root.appendChild(out[i]);
    };
    comp.__render();
    if (typeof comp.componentDidMount === 'function') comp.componentDidMount();
  }

  if (document.readyState === 'loading') document.addEventListener('DOMContentLoaded', boot);
  else boot();
})();
