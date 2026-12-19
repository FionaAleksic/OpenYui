// OpenYui: original holographic structure and animation, recolored in Sakura pink.
// Modified by OpenYui contributors, December 2026.
export const YUI_CSS = `
.jv{--bg:#09030e;--panel:rgba(24,7,24,.52);--text:#ffebf8;--muted:#cca4c5;
  background:radial-gradient(ellipse at 50% 45%,color-mix(in srgb,var(--acc) 15%,#21051d) 0%,var(--bg) 55%,#000 100%)}
.jv-system{color:#ffd0eb}
.jv-drawer{background:#180b20}
.jv-drawer select,.jv-drawer label>input:not([type]){background:#27112d}
.jv-look-humanoid{background:#08030b;--panel:rgba(20,5,21,.36)}
.jv-vis-pill:hover,.jv-vis-pill.jv-on,.jv-icon-on{color:#190812}
.jv-code{font-size:10px;letter-spacing:.11em;color:var(--muted)}
.yui-fullname{font-size:10px;letter-spacing:.10em;line-height:1.4;margin-top:8px;max-width:380px}
@media(max-width:1023px){.jv-top{padding:14px 16px;gap:12px}.yui-fullname{font-size:10px;letter-spacing:.02em;max-width:240px}}
@media(max-width:560px){.jv-top{flex-wrap:wrap;gap:10px;padding:12px 14px}.jv-top-right{margin-left:auto;gap:7px}.jv-icon{width:37px;height:37px}.jv-brand{font-size:18px}.jv-sub{font-size:10px;letter-spacing:.08em}.yui-fullname{max-width:220px}.jv-mode-pills{gap:7px}.jv-vis-pill{padding:8px 12px}}
`;
