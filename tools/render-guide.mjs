// Optional maintainer tool. Run from the repository root with marked 17 available.
// Only use reviewed local documentation as input.
import { readFileSync, writeFileSync } from 'node:fs';
import { createRequire } from 'node:module';
const { marked } = createRequire(import.meta.url)('marked');
const root = 'examples/jfsr/';
const sections = [
  ['start','阅读路线','README.md'],['scope','选题与代表论文','JOURNAL_GUIDE.md'],
  ['numbers','逐篇统计','STATISTICS.md'],['writing','摘要与写法','LANGUAGE_STYLE_GUIDE.md'],
  ['figures','图表与量级','TABLES_FIGURES_GUIDE.md'],['rules','证据与待核事项','EVIDENCE.md'],
  ['check','投稿检查单','SUBMISSION_CHECKLIST.md'],['letter','投稿信','templates/cover_letter_template.md'],
  ['reply','逐条回复信','templates/response_to_referees_template.md'],['build','编译指南','latex/BUILD.md']
];
const nav = sections.map(([id,title],i)=>'<a href="#'+id+'"><span>'+String(i+1).padStart(2,'0')+'</span>'+title+'</a>').join('');
const chapters = sections.map(([id,title,file])=>{
 let html = marked.parse(readFileSync(root+file,'utf8'));
 for(const [anchor,,dest] of sections) html=html.replaceAll('href="'+dest+'"','href="#'+anchor+'"');
 html=html.replaceAll('<table>','<div class="table"><table>').replaceAll('</table>','</table></div>');
 if(id==='numbers') html=html.replace('Journal of Financial Services Research · 样本统计','JFSR · 样本统计');
 if(id==='check'){
   html=html.replace(/<li>(.*?)<\/li>/g,'<li><label>$1</label></li>').replaceAll('disabled=""','').replaceAll('disabled','');
   html=html.replace('</h1>', '</h1><small>此处可临时勾选，刷新后重置。需要保留记录时，请另存 <a href="SUBMISSION_CHECKLIST.md">检查单原件</a>。</small>');
 }
 html=html.replace(/<table>([\s\S]*?)<\/table>/g, (_,body)=>{
   const heads=Array.from(body.matchAll(/<th[^>]*>([^<]+)<\/th>/g),m=>m[1]);
   return '<table>'+body.replace(/<tr>([\s\S]*?)<\/tr>/g,(_,tr)=>{
     let i=0;
     return '<tr>'+tr.replace(/<td([^>]*)>/g,(_,a)=>'<td data-name="'+heads[i++]+'"'+a+'>')+'</tr>';
   })+'</table>';
 });
 return '<section id="'+id+'"><div class="label">JFSR　/　'+title+'</div>'+html+'</section>';
}).join('\n');
const head = `<!doctype html><html lang="zh-CN"><head><meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1"><title>JournalKit · JFSR 案例手册</title>
<style>
*{box-sizing:border-box}html{scroll-padding-top:22px}
body{background:#faf9f5;color:#152f34;margin:0;font:16px/1.85 -apple-system,BlinkMacSystemFont,"PingFang SC","Microsoft YaHei",sans-serif}
.layout{max-width:1170px;margin:auto;display:grid;grid-template-columns:232px minmax(0,1fr);gap:42px;padding:0 34px}
nav{position:sticky;top:0;align-self:start;padding-top:42px;max-height:100vh;overflow:auto}
a{color:#006452;text-underline-offset:4px;overflow-wrap:anywhere}
nav a{display:block;padding:6px 5px;text-decoration:none;font-size:14px}
nav a:hover{background:#e6ede9}nav span,.label{font:600 12px/1.6 ui-monospace,Menlo,monospace;letter-spacing:1px;color:#94502f}
nav span{margin-right:14px}.home{font:bold 23px Georgia,serif;color:#152f34;padding:0 0 20px}
main{min-width:0;padding-bottom:100px}
section{padding:38px 0 30px;border-bottom:1px solid #cbd4d2;overflow-wrap:anywhere}
h1{font:700 32px/1.4 Georgia,"Songti SC",STSong,serif;margin:8px 0 20px}h2{font-size:21px;margin:30px 0 9px;line-height:1.45}p{margin:12px 0}
.table{overflow-x:auto;border:1px solid #d9ddd7;border-radius:6px;margin:20px 0}
table{border-collapse:collapse;background:#fff;width:100%;font-size:14px;line-height:1.65}
th,td{padding:11px 14px;vertical-align:top;text-align:left;border-bottom:1px solid #e6e9e5;min-width:72px}
th{background:#eaf0ea}td:first-child{min-width:92px}tr:last-child td{border:none}
#rules th:last-child{min-width:116px}#rules td:nth-child(2){width:24%}#scope td:nth-child(2){width:33%}
#numbers td:first-child{min-width:125px}#numbers tr:nth-child(2n){background:#f7f8f5}
pre,code{font:14px/1.7 ui-monospace,Menlo,monospace;background:#e9eee9;border-radius:4px}
code{padding:1px 3px}pre{padding:16px;overflow:auto}ul,ol{padding-left:23px}li{padding:3px 0}
blockquote{border-left:2px solid #006452;margin:0;padding:0 20px;color:#50646a}
#check ul{list-style:none;padding-left:0}input[type=checkbox]{accent-color:#006452}#check label{cursor:pointer}
.back{display:inline-block;margin-top:25px}
@media(max-width:780px){.layout{display:block;padding:0 20px}nav{position:static;padding:20px 0 12px;border-bottom:1px solid #d7dcd4;display:grid;grid-template-columns:1fr 1fr}nav span{margin-right:6px}nav a{font-size:13px}.home{grid-column:1/-1}h1{font-size:25px;text-wrap:balance}section{padding:24px 0}.table{font-size:13px}th,td{padding:8px;min-width:94px}td:first-child{min-width:82px}}
@media(max-width:650px){
.table{overflow:visible;border:none}
table,tbody,tr,td{display:block;width:100%!important;min-width:0!important}
thead{display:none}tr{border:1px solid #d7dcd4;border-radius:6px;margin-bottom:14px}
td{display:grid;grid-template-columns:86px minmax(0,1fr);gap:4px 8px;padding:9px 11px;text-align:left!important}
td:before{content:attr(data-name);grid-row:1 / span 12;color:#50646a;font-weight:600;font-size:12px}
#start td,#rules td,#figures td,#scope td,#writing td{display:block}
#start td:before,#rules td:before,#figures td:before,#scope td:before,#writing td:before{display:block}
}
@media print{nav,.back{display:none}.layout{display:block;padding:0}body{font-size:11pt;background:white}section{break-before:page;border:none;padding-top:0}section:first-child{break-before:auto}table{font-size:9pt}td,th{min-width:0!important;padding:5px}tr{break-inside:avoid}pre{white-space:pre-wrap}h1,h2{break-after:avoid}}
</style></head><body><div class="layout"><nav><a class="home" href="../../开始使用.html">← JournalKit</a>`;
writeFileSync(root+'guide.html', head+nav+'</nav><main>'+chapters+
  '<a class="back" href="#start">回到顶部 ↑</a></main></div></body></html>\n');
