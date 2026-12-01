# zh-TW tells

For Taiwan Traditional Chinese text. Term and punctuation rules live in `../../translator/references/languages/zh-TW.md`; the main one is that technical terms stay in English. These tells are community observations with no measured frequencies. The rules in `tells.md` (one sighting or a cluster, what is not a tell) apply here too.

Order of work: delete what adds nothing, then make the rest specific from the author's facts, then reduce formatting.

## Sentence patterns

| Pattern | Before | After |
|---|---|---|
| 否定對比 | 這不只是一個 pipeline，更是一種思維的轉變。 | 這個 pipeline 把三個步驟合成一個指令。 |
| 空洞分析收尾 | recall 提高到 99.2%，展現了本方法的強大潛力。 | recall 提高到 99.2%。 |
| 鋪陳開場 | 值得注意的是，coverage 低於 10× 的樣本應該排除。 | coverage 低於 10× 的樣本應該排除。 |
| 假深度 | 說到底，QC 的本質是信任。 | QC 決定哪些樣本可以進入分析。 |
| 迴避「是」 | GRCh38 在本研究中扮演參考座標的角色。 | 本研究以 GRCh38 為 reference genome。 |
| 公式化結尾 | 儘管仍有挑戰，未來發展值得期待。 | 改寫成下一步與時間；沒有就刪除。 |
| 模糊歸屬 | 許多研究指出這個方法很好。 | 附上作者提供的文獻；沒有就標示缺來源。 |
| 翻譯腔 | 我們對資料進行了過濾的動作。 | 我們過濾了資料。 |
| 對話殘留 | 希望這對您有幫助！ | 刪除。 |

Also check: stacked 「可能、或許、一定程度上」, reflex lists of three, a closing 「總而言之」 or 「綜上所述」 paragraph that repeats the text, bold lead-ins on every bullet, and half-width punctuation next to Chinese.

## Wording from outside Taiwan

Change these in general prose; leave quotations, product names, and words the text discusses.

| Found | Use |
|---|---|
| 視頻 | 影片 |
| 軟件、硬件 | 軟體、硬體 |
| 服務器 | 伺服器 |
| 屏幕、鼠標 | 螢幕、滑鼠 |
| 默認 | 預設 |
| 信息 | 資訊、訊息 |
| 反饋 | 回饋 |
| 立馬 | 馬上 |
| 賦能、抓手、閉環 | rewrite with who can do what, or which steps connect |

Check the sense before changing 質量 (mass in physics and mass spectrometry), 水平 (horizontal), and 支持.

## Sources

Checked 2026-12-01. Examples are our own.

* Raymondhou0917/speak-human-tw (MIT; pattern list and localization file read in part). https://github.com/Raymondhou0917/speak-human-tw
* It credits the Chinese Wikipedia page on features of AI-generated text, which we did not read.
