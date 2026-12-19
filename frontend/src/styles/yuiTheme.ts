// Modified by OpenYui contributors, December 2026.
// OpenYui design: original companion core and Sakura palette.
// Modified by the OpenYui contributors, December 2026.
export const YUI_CSS = `
.jv{--bg:#fff5f9;--panel:#fffdfd;--line:#ead0dd;--text:#42263a;--muted:#75566b;
 background:radial-gradient(ellipse at 50% 45%,#fff 0%,#fff2f8 53%,#fce5f0 100%);font:15px/1.5 "Segoe UI Variable","Segoe UI",system-ui,sans-serif}
.jv-grid{background-image:radial-gradient(#e9a7c7 1px,transparent 1px);background-size:28px 28px;opacity:.22;mask-image:none}
.jv-top{padding:18px 26px;background:#fffafb;border-bottom:1px solid #efd9e4;gap:12px}
.yui-brand-row{display:flex;align-items:center;gap:12px;min-width:0}
.yui-mark{width:44px;height:44px;flex:none;display:grid;place-items:center;background:#f9d4e5;border-radius:16px;border:1px solid #edb3cf;position:relative}
.yui-mark span{width:23px;height:20px;background:#fff8fc;border-radius:48% 48% 44% 44%;box-shadow:0 2px 6px #d69abe;position:relative}
.yui-mark span:before,.yui-mark span:after{content:"";position:absolute;top:7px;width:3px;height:4px;background:#6c3357;border-radius:99px}
.yui-mark span:before{left:6px}.yui-mark span:after{right:6px}
.yui-mark-large{width:80px;height:80px;border-radius:28px;transform:scale(1.05);margin-bottom:14px}
.yui-mark-large span{transform:scale(1.7)}
.jv-brand{font:700 29px/1.04 "Segoe UI Variable","Segoe UI",sans-serif;letter-spacing:-.7px;color:#963260;text-shadow:none}
.yui-code{font-size:10px;font-weight:650;letter-spacing:.04em;color:#83566f;margin-left:4px;vertical-align:middle}
.jv-sub{font:12px/1.4 "Segoe UI",sans-serif;letter-spacing:0;text-transform:none;color:var(--muted);margin:3px 0 0}
.yui-connection{font-size:11px;font-weight:600;display:flex;align-items:center;gap:6px;color:#547763;margin-top:3px}
.yui-connection span{width:7px;height:7px;border-radius:50%;background:#67a985}
.jv-clock{font-family:"Segoe UI Variable","Segoe UI",sans-serif}.jv-clock span{font-size:20px;letter-spacing:-.5px;font-weight:650}.jv-clock small{letter-spacing:0;text-transform:none}
.jv-icon,.jv-mic{color:#71445e;background:#fff9fc;border-color:#ecd2df;border-radius:13px}
.jv-icon:hover:not(:disabled),.jv-mic:hover{background:#fce0ed;border-color:#d989b5;color:#8f2f60}
.jv-icon-on,.jv-mic.on{background:#b83272!important;color:white!important;border-color:#b83272;box-shadow:none}
.jv-panel{background:var(--panel);box-shadow:0 8px 26px #a4427410;border-radius:18px;border:1px solid #ecd7e2;padding:16px 18px;backdrop-filter:none}
.jv-panel:before,.jv-panel:after{display:none}
.jv-panel h2,.jv-drawer h2,.jv-tour h2{font:700 15px/1.3 "Segoe UI Variable","Segoe UI",sans-serif;letter-spacing:0;text-transform:none;color:#783653}
.jv-stage{gap:20px}
.jv-log{width:min(360px,28vw);top:20px;left:26px;max-height:calc(100% - 35px)}
.jv-right{width:min(310px,26vw);top:20px;right:26px;bottom:15px;mask-image:none;scrollbar-width:thin}
.jv-log-body{gap:10px}.jv-line{padding:10px 12px;border-radius:14px;background:#fdf0f6;overflow-wrap:anywhere;line-height:1.55}
.jv-user{background:#fffafc;border:1px solid #f1dce7}.jv-ultron{background:#f6e1ec}
.jv-line b{font:650 12px/1.5 "Segoe UI",sans-serif;letter-spacing:0;text-transform:none;color:#75566b;margin-bottom:3px}
.jv-ultron b{color:#983568}.jv-system{background:#fff7eb;color:#84562e}
.jv-core-wrap{gap:16px}
.jv-core{width:min(49vh,37vw,410px)}
.jv-rings{opacity:.42;filter:none;stroke:#e49ac0}
.jv-canvas{opacity:.11;filter:saturate(.6)}
.yui-companion{position:absolute;inset:15%;border-radius:50%;background:radial-gradient(at 36% 24%,#fff 0%,#ffe4f2 51%,#eeb3d5 100%);border:1px solid #f2c7dc;box-shadow:0 18px 55px #b8497d26,inset 0 0 30px #fff9;display:grid;place-items:center;transition:transform .35s ease}
.yui-face{width:62%;height:53%;position:relative;border-radius:48% 48% 42% 42%;background:#fff9fc;border:1px solid #f4d9e7;box-shadow:0 6px 16px #a440751c;transform:translateY(4%)}
.yui-petal{position:absolute;width:25%;height:36%;top:12%;border-radius:70% 25% 60% 40%;background:#f9d3e6;border:1px solid #edb4d2}
.yui-petal-left{left:22%;transform:rotate(-30deg)}.yui-petal-right{right:22%;transform:rotate(30deg) scaleX(-1)}
.yui-eye{position:absolute;width:9%;height:19%;top:34%;background:#6c3455;border-radius:70%;box-shadow:inset 1px 2px #b987a5}
.yui-eye.left{left:30%}.yui-eye.right{right:30%}
.yui-cheek{position:absolute;width:15%;height:8%;top:58%;border-radius:50%;background:#ec99bd;opacity:.6}
.yui-cheek.left{left:15%}.yui-cheek.right{right:15%}
.yui-smile{position:absolute;left:45%;top:52%;width:10%;height:10%;border-bottom:2px solid #824365;border-radius:0 0 80% 80%}
.yui-sparkle{position:absolute;right:9%;top:14%;font-size:clamp(18px,3vw,34px);color:#bf6595}
.jv-listening .yui-companion{transform:scale(1.04);box-shadow:0 12px 70px #df78b755}
.jv-thinking .yui-companion{animation:yui-breathe 1.8s ease-in-out infinite}
.jv-speaking .yui-smile{top:55%;height:11%;border:0;background:#b9789a;animation:yui-talk .52s ease-in-out infinite alternate}
@keyframes yui-breathe{50%{transform:translateY(-5px) scale(1.035)}}@keyframes yui-talk{to{height:5%;top:59%}}
.jv-status{font:650 15px/1.4 "Segoe UI",sans-serif;letter-spacing:0;text-transform:none;color:#8f3662}
.jv-dot{background:#d85e98;box-shadow:0 0 12px #f0afd1}.jv-live{font-size:14px;color:#75566b}
.jv-vis-pill{background:#fffafd;color:#793c5c;border:1px solid #e8c9da;font:600 13px/1.4 "Segoe UI",sans-serif;letter-spacing:0;text-transform:none;padding:9px 14px;box-shadow:none}
.jv-vis-pill:hover,.jv-vis-pill.jv-on{background:#b83272;color:#fff;box-shadow:none}
.jv-bar{background:#fffdfd;border:1px solid #e6bed5;border-radius:18px;box-shadow:0 10px 28px #ad37731c;margin-bottom:22px}
.jv-bar button[type=submit]:not(:disabled){background:#b83272;color:#fff;border-color:#b83272}
.jv-drawer{background:#fff9fc;color:#42263a;box-shadow:-10px 0 30px #7f396b20}
.jv-drawer select,.jv-drawer label>input:not([type]){background:#fff;color:#42263a;border-color:#e4bbd1}
.jv-drawer legend{font-weight:650;color:#783653}.jv-swatches{flex-wrap:wrap}
.jv-swatches button{box-shadow:none}.jv-swatches button.on{border-color:#42263a}
.jv-reset{background:#fff;color:#75566b;border-color:#e5bfd1}.jv-reset:hover{background:#fce5f1;color:#783653}
.jv-scrim{background:#4b234455}.jv-tour-scrim{background:#4b234466}
.jv-sys dt,.jv-meter span,.jv-feed b,.jv-sum{letter-spacing:0;text-transform:none}
.jv-track:before{background:#c9548c;box-shadow:none}.jv-track svg{stroke:#b83272;filter:none}
.jv-ring .fg{filter:none;stroke:#b83272}.jv-hot b,.jv-ring.jv-hot .fg{color:#986111;stroke:#b47c35}
.jv-sev-critical,.jv-sev-high{color:#b42e46}.jv-sev-medium{color:#a76b20}.jv-sev-low{color:#946b21}.jv-sev-info{color:#406879}
.jv-test-passed{color:#34764e}.jv-test-failed{color:#a3264c}
.jv-vision-full{background:transparent}.jv-vision-full .jv-top{background:#fffafbe8}.jv-vision-full .jv-status{background:#fff9fc;color:#783653}
.jv-look-humanoid{background:#fff1f7}.jv-look-humanoid .jv-grid{display:block}.jv-look-humanoid .jv-core{display:block;width:min(61vh,43vw,500px)}.jv-look-humanoid .jv-core-wrap{align-self:center;margin-bottom:0}
@media(max-width:1023px){.jv-look-humanoid .jv-core{width:min(65vw,35vh)}.jv-top{padding:12px 16px}.jv-core{width:min(60vw,33vh)}.jv-log{width:100%;max-height:30vh;left:auto;top:auto}.jv-right{display:none}.jv-core-wrap{gap:8px}.jv-stage{gap:8px}.jv-brand{font-size:24px}}
@media(max-width:520px){.jv-top{padding:10px 12px;flex-wrap:wrap;gap:8px}.jv-top-right{gap:5px;margin-left:auto}.jv-icon{width:36px;height:36px}.yui-mark{width:35px;height:35px;border-radius:11px}.jv-sub{font-size:10px}.jv-brand{font-size:22px}.yui-code{font-size:9px}.jv-panel{padding:10px 12px}.jv-bar{margin-bottom:12px}.jv-core{width:min(62vw,31vh)}.jv-status{font-size:13px}.jv-vis-pill{padding:7px 10px;font-size:12px}}
@media(prefers-reduced-motion:reduce){.yui-companion,.yui-smile{animation:none!important;transition:none}}
`;
