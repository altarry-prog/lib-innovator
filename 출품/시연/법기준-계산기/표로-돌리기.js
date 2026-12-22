// 여러 관을 한 번에: node 표로-돌리기.js <관들.csv> <결과.csv>
// 첫 줄 칸 이름: 관,설립,종류,도서관면적,연면적,사서,장서,서비스,시도인구,관수,작은,어린이등,쉬는관 (모르면 비움)
// 규칙은 계산기.html 안의 것을 그대로 읽어 쓴다.
const fs = require("fs"), path = require("path");
const html = fs.readFileSync(path.join(__dirname, "계산기.html"), "utf8");
const 계산 = new Function(/<script id="rules">([\s\S]*?)<\/script>/.exec(html)[1] + "\nreturn 계산;")();
const [, , 들, 날] = process.argv;
if (!날) { console.log("쓰는 법: node 표로-돌리기.js <관들.csv> <결과.csv>"); process.exit(1); }
const 칸나눔 = l => { const o = []; let s = "", q = false; for (const c of l) { if (c === '"') q = !q; else if (c === "," && !q) { o.push(s); s = ""; } else s += c; } return [...o, s]; };
const [머리, ...줄] = fs.readFileSync(들, "utf8").replace(/^\ufeff/, "").trim().split(/\r?\n/).map(칸나눔);
const 폭 = x => x.판정 === "대상 아님" ? "해당 없음" : x.lo === null ? "모름" : x.hi === null ? x.lo + "~" : x.lo === x.hi ? x.lo : x.lo + "~" + x.hi;
const out = [["관", "사서_기준", "장서_기준", "갈리는_면적", "사서_판정", "장서_판정"]];
for (const l of 줄) { const d = Object.fromEntries(머리.map((h, i) => [h, l[i]])), r = 계산(d); out.push([d.관, 폭(r.사서), 폭(r.장서), r.갈리는면적 ?? "모름", r.사서.판정, r.장서.판정]); }
fs.writeFileSync(날, "\ufeff" + out.map(r => r.join(",")).join("\n") + "\n");
console.log(out.length - 1 + "관 씀. 법 위반 판정이 아닙니다.");
