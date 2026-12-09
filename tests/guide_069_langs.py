"""0.69.1 : textes du guide en allemand, chinois, espagnol, italien et japonais (même plan que le français et l'anglais
de guide_069.py ; les mots en gras reprennent ceux de l'interface dans chaque langue). Pas de « % » seul : le texte
passe par « % parts »."""

G = {}
TITLE = {}

# ------------------------------------------------------------------------------------------------------------ allemand
TITLE["de"] = ("Benutzerhandbuch", "OrcaSlicer-2.5-Plugin für den Snapmaker U1 und multiACE von decay71")
G["de"] = [
 ("cover", None),
 ("1. Installieren und verbinden", """
<p>multiACE Bridge ist ein Plugin für OrcaSlicer 2.5 und den Snapmaker U1. Mit <b>multiACE</b> (dem Projekt von decay71) auf der U1 verwaltet es deine MMU (deine ACE-Einheiten), deine Spulen und den Druck. Ohne multiACE zeigt es den Druck, die Kamera und den Verlauf, lädt und entlädt die Köpfe und druckt trotzdem.</p>
<ol><li>In OrcaSlicer: <b>Plugins › Orca Cloud</b>, <b>multiACE Bridge</b> abonnieren und dann unter Plugins <b>ankreuzen</b>.</li>
<li><b>Starteinstellungen</b> (beim ersten Start): die Sprache, <b>deine U1</b> (Name und Adresse, Schaltfläche <b>Testen</b>) und die Optionen.</li>
<li>Erste Verbindung: OrcaSlicer fragt nach dem Netzwerkzugriff auf deine U1. Antworte einmal mit <b>Ja</b>.</li>
<li>Das Plugin fügt deinen U1-Prozessprofilen den Schritt <b>„multiACE : envoyer au Preflight“</b> hinzu (so heißt er in OrcaSlicer): <b>speichere das Profil</b>, damit er bleibt.</li>
<li>Nicht weiter? Die Schaltfläche <b>Anleitung</b> unten im Panel öffnet dieses Handbuch.</li></ol>
<p class="note">Das Plugin macht nie etwas von selbst auf der U1: jede Aktion beginnt mit einem Klick. Aktionen kommen in eine Warteschlange, mit automatischem Homing bei Bedarf (Option).</p>"""),
 ("2. Das Panel", """
<p>Das Panel liegt rechts in OrcaSlicer. Oben: Name und Zustand der U1, dann Ausblenden, <b>Optionen</b> und <b>Aktualisieren</b>.</p>
<div class="two">%(panel)s<div>
<h3>Laufender Druck</h3><p>Zustand, Fortschritt, <b>Pause</b> / <b>Stoppen</b> (zwei Klicks zum Stoppen) und die <b>große Kamera</b> in einer Zeile. Darunter: der Farbstreifen deines Plans mit jedem Wechsel, die Schicht, die Restzeit und die Endzeit.</p>
<h3>Die Spulenkarte</h3><p>Die 4 Köpfe oben, eine Zeile pro MMU. Eine durchgezogene Linie verbindet einen Kopf mit der geladenen Spule, eine gestrichelte mit einer Spule in der Warteschlange.</p>
<ul><li><b>Restfilament in Farbe</b>: der verbrauchte Teil der Spule ist grau, die Farbe bleibt sichtbar.</li>
<li>Die <b>Slot-Nummer</b> oben rechts, <b>„T2“</b> oben links auf der Spule, die in einem Kopf ist.</li>
<li>Links neben jedem MMU: Feuchtigkeit, Temperatur und <b>Trocknen</b>.</li></ul>
<h3>Mehrere U1</h3><p>Bis zu 8: ein Chip pro U1 und eine Karte (Pause, Stoppen, Kamera) für jede andere U1, die druckt.</p></div></div>"""),
 ("3. Eine Spule bearbeiten", """
<div class="two">%(editor)s<div>
<p><b>Klicke auf eine Spule</b>: ihre Karte öffnet sich mit dem Editor, ohne weitere Schaltfläche.</p>
<ul><li>Aktionen: <b>Laden in T1</b>, <b>Wechseln in T1</b>, <b>Entladen</b>, <b>Fluss kalibrieren</b> (PA auf der Spule gespeichert).</li>
<li><b>Farbe</b>: ein Farbfeld, oder klicke auf den Kreis der Karte für jede beliebige Farbe.</li>
<li><b>Material</b> und <b>Typ</b> als Schaltflächen (PLA, PETG, ABS, ASA, TPU, Anderes Material; Basic, Matte, Silk, HF, CF), <b>Marke</b>.</li>
<li><b>Rest</b>: ein Schieberegler oder das Gewicht in Gramm; <b>Neue Spule</b> setzt das volle Gewicht zurück.</li>
<li><b>Spule</b>: der Eintrag der multiACE-Spulentabelle für diesen Slot (Gewicht, PA). Die <b>Suche</b> versteht: eine Farbe auf Englisch oder Französisch („yellow“, „jaune“, „gold“), eine Marke, <b>#43</b>, <b>mmu 1 slot 2</b>, <b>stock</b>, <b>more than 500 g</b>, <b>600</b> (500 bis 700 g), in beliebiger Reihenfolge, mit oder ohne Akzente.</li>
<li><b>Speichern</b>; <b>Zurück zu RFID</b> löscht deine Eingaben.</li></ul>
<p class="note">Die Karte bleibt beim Tippen unverändert, auch wenn die U1 einen neuen Zustand sendet.</p></div></div>"""),
 ("4. Die Kacheln", """
<div class="two">%(tiles)s<div>
<p>Sechs Kacheln unter der Karte. Ein Klick öffnet eine Kachel, ein weiterer schließt sie.</p>
<ul><li><b>Druckbett</b>: Bettkalibrierung (Temperatur nach Wahl, bestätigt mit einem Blick auf das Foto des Druckbetts) und Druckbett absenken.</li>
<li><b>Kamera</b>: Kamera und Bildschirm der U1 oben oder unten im Panel, Kamera neu starten, <b>Große Kamera</b> (Fortschritt, Gehäuse, Live-Einstellungen, Z-Babystep).</li>
<li><b>Spulen</b>: „Meine Spulen“, dein ganzer Bestand, sortiert nach Farbe, Ort oder Gewicht, mit Filtern und Hinweisen.</li>
<li><b>Verlauf</b>: deine letzten Drucke mit Vorschaubild; <b>Erneut drucken</b>, sobald die Spulen geprüft sind.</li>
<li><b>Trocknen</b>: ein MMU, seine Temperatur und Dauer (1 h bis 7 Tage; über 10 h bleibt der PC mit OrcaSlicer an).</li>
<li><b>Fehler</b>: die letzten Fehler der Konsole der U1.</li></ul></div></div>"""),
 ("5. Drucken", """
%(window)s
<p>Slice in OrcaSlicer, dann <b>Exportieren</b> oder <b>Drucken</b>: das Druckfenster öffnet sich. Bridge führt <b>den Preflight deiner U1</b> aus (den multiACE-Code deiner Version): die U1 entscheidet, Bridge zeigt es und wendet deine Wahl an.</p>
<ul><li>Oben: die Datei, ihre Filamente und Gramm; <b>ein einziger Hinweis</b>, wenn etwas nicht passt (andere Farbe als im Projekt, fast leere Spule, Düse).</li>
<li>Links, <b>Spulen</b>: <b>Jetzt</b> (deine Spulen) oder <b>Vorschlag der U1</b> (ihre Anordnung, mit der Zahl der Wechsel), auf derselben Karte. <b>Ziehe den Chip eines Filaments</b> auf eine Spule, um sie zu erzwingen.</li>
<li><b>Diese Anordnung wählen</b>, dann <b>Schritt für Schritt platzieren</b>: ein Handgriff nach dem anderen, <b>erledigt</b>, einen Handgriff zurück.</li></ul>"""),
 ("6. Plan, Start und Ende", """
%(window_u1)s
<ul><li>Rechts <b>der Plan, den die U1 gewählt hat</b>, ein Balken pro Kopf (jeder Farbwechsel ist ein Wechsel). <b>Pläne vergleichen</b>: Zeit, Wechsel, Spülmenge und der Umfang (Geladene Spulen oder Alle Slots).</li>
<li><b>Beim Start</b>: Bettkalibrierung (auf der gedruckten Fläche), Fluss (PA) pro Kopf, sanfte Fahrt zur Spüllinie, Zeitraffer, Gehäuselüfter. Details erscheinen nur bei angekreuztem Kästchen.</li>
<li><b>Am Ende</b>: Köpfe entladen. <b>Druckereinstellungen</b> (eingeklappt, mit Zusammenfassung): Auto-Refill, Licht, Erkennungen.</li>
<li>Unten: das Auge (Vorschau), <b>Druck starten</b> und ⋯: Senden ohne Start, In die multiACE-Warteschlange stellen, Auf einer anderen U1 drucken, Geführter Modus.</li></ul>
<p class="note">Beim Druckstart frisst die U1 den G-Code. Guten Appetit!</p>"""),
 ("7. Kopfmodus", """
<div class="two">%(head)s<div>
<p>Im Kopfmodus versorgt jedes MMU einen Kopf; die anderen Köpfe haben eine <b>seitliche Zuführung</b>. Das Panel zeigt <b>eine Spalte pro Kopf</b> mit ihrer Quelle: das MMU und seine Slots oder die seitliche Zuführung. Klicke auf eine Spule, um ihre Karte zu öffnen, wie im Multi-Modus.</p>
<p>Im Fenster schlägt die U1 auch ihre Pläne vor (Wie geladen, Optimiert, Pro Schicht, weniger Mischungen). Nur „Wie geladen“ nutzt die Spulen, die du erzwingst.</p></div></div>"""),
 ("8. U1 ohne multiACE", """
%(noma)s
<ul><li><b>Panel</b>: der laufende Druck, die Kamera, der Bildschirm, der Verlauf und die 4 Köpfe. <b>Entladen</b> / <b>Laden</b> (zwei Klicks): der eigene Befehl der U1 (FEED_AUTO). Zum Laden zuerst das Filament in die Zuführung des Kopfes schieben. Nicht während eines Drucks.</li>
<li><b>Druckfenster von Bridge</b>: der Kopf, der jedes Filament druckt, und was die U1 darin hat (gleiche Farbe, andere Farbe, anderes Material, leerer Kopf), Bett- und Flusskalibrierung, Zeitraffer, Entladen am Ende, Druckereinstellungen, <b>Starten</b> oder <b>Senden ohne Start</b>.</li>
<li>Option <b>„Druckfenster von Bridge auch ohne multiACE“</b>: nicht angekreuzt sendet OrcaSlicer wie gewohnt.</li></ul>"""),
 ("9. U1-Tab, Benachrichtigungen, Optionen", """
<ul><li><b>Tab „U1“</b> (Option, beim nächsten Start von OrcaSlicer): die große Kamera mit einem Etikett pro Kopf, der Fortschritt und die Zusammenfassung am Druckende mit Foto.</li>
<li><b>Bei Druckende benachrichtigen</b>: Benachrichtigung von Windows und OrcaSlicer (der PC bleibt mit OrcaSlicer an).</li>
<li><b>Optionen</b>: deine U1, die Sprache (7 Sprachen), die Druckvorbereitung, der MMU-Schutz, automatisches Homing, das Panel, der geführte Modus.</li></ul>
<h3>Wenn etwas schiefgeht</h3>
<ul><li><b>Fehler</b> (Kachel): die letzten Fehler der U1.</li>
<li><b>Not-Aus</b> unten im Panel (zwei Klicks), dann <b>Firmware neu starten</b>.</li>
<li><b>Zurücksetzen</b> in der Karte eines Kopfes: alles entladen und den Speicher Kopf → Slot von multiACE leeren.</li>
<li><b>Verbesserung vorschlagen</b>: eine vorausgefüllte GitHub-Seite, die du selbst abschickst.</li></ul>
<h3>Danke</h3><p><b>multiACE ist das Projekt von decay71</b>: sein Code macht die ganze eigentliche Arbeit. Danke an ihn und die Mitwirkenden von multiACE, das OrcaSlicer-Team und paxx. Kostenloses Plugin (GPL-3.0), bereitgestellt wie es ist, ohne jede Gewährleistung. github.com/Dragg30000/multiace-bridge · ko-fi.com/dragg</p>
<p class="sig">Dragg mit seinem Freund Claude</p>"""),
]

# ------------------------------------------------------------------------------------------------------------ chinois
TITLE["zh"] = ("使用指南", "适用于 Snapmaker U1 和 decay71 的 multiACE 的 OrcaSlicer 2.5 插件")
G["zh"] = [
 ("cover", None),
 ("1. 安装与连接", """
<p>multiACE Bridge 是用于 Snapmaker U1 的 OrcaSlicer 2.5 插件。U1 上装有 <b>multiACE</b>（decay71 的项目）时，它管理你的 MMU（你的 ACE）、料盘和打印。没有 multiACE 时，它显示打印、摄像头和历史记录，装载和卸载打印头，并且照样可以打印。</p>
<ol><li>在 OrcaSlicer 中：<b>插件 › Orca Cloud</b>，订阅 <b>multiACE Bridge</b>，然后在插件列表中<b>勾选</b>它。</li>
<li><b>初始设置</b>（首次启动）：语言、<b>你的 U1</b>（名称和地址，<b>测试</b>按钮）以及选项。</li>
<li>首次连接：OrcaSlicer 会请求访问你的 U1 的网络权限。回答<b>是</b>，只需一次。</li>
<li>插件会在你的 U1 工艺预设中加入步骤 <b>“multiACE : envoyer au Preflight”</b>（OrcaSlicer 中的名称）：<b>请保存预设</b>以保留它。</li>
<li>迷路了？面板底部的<b>指南</b>按钮会打开本指南。</li></ol>
<p class="note">插件从不自行在 U1 上执行任何操作：每个动作都从一次点击开始。动作会排队执行，需要时自动归零（选项）。</p>"""),
 ("2. 面板", """
<p>面板位于 OrcaSlicer 右侧。顶部：U1 的名称和状态，然后是隐藏、<b>选项</b>和<b>刷新</b>。</p>
<div class="two">%(panel)s<div>
<h3>正在打印</h3><p>状态、进度、<b>暂停</b> / <b>停止</b>（停止需点击两次）以及<b>大摄像头画面</b>，都在一行。下方：你的方案的颜色条及每次换料、当前层、剩余时间和结束时间。</p>
<h3>料盘图</h3><p>顶部是 4 个打印头，每个 MMU 一行。实线将打印头与已装载的料盘相连，虚线表示排队中的料盘。</p>
<ul><li><b>彩色显示剩余耗材</b>：料盘已用部分变灰，颜色依然可见。</li>
<li>右上角是<b>槽位编号</b>，装在打印头中的料盘左上角显示 <b>“T2”</b>。</li>
<li>每个 MMU 左侧：湿度、温度和<b>干燥</b>。</li></ul>
<h3>多台 U1</h3><p>最多 8 台：每台 U1 一个标签，其他正在打印的 U1 各有一张卡片（暂停、停止、摄像头）。</p></div></div>"""),
 ("3. 编辑料盘", """
<div class="two">%(editor)s<div>
<p><b>点击一个料盘</b>：它的卡片连同编辑器一起打开，无需其他按钮。</p>
<ul><li>操作：<b>装载到 T1</b>、<b>换料到 T1</b>、<b>卸载</b>、<b>校准流量</b>（PA 保存在料盘上）。</li>
<li><b>颜色</b>：一个色块，或点击卡片上的圆圈选择任意颜色。</li>
<li><b>材料</b>和<b>类型</b>以按钮形式显示（PLA、PETG、ABS、ASA、TPU、其他材料；Basic、Matte、Silk、HF、CF），以及<b>品牌</b>。</li>
<li><b>剩余</b>：滑块或以克为单位的重量；<b>新料盘</b>恢复满重。</li>
<li><b>料盘</b>：与该槽位关联的 multiACE 料盘表条目（重量、PA）。<b>搜索</b>可识别：英文或法文颜色（“yellow”、“jaune”、“gold”）、品牌、<b>#43</b>、<b>mmu 1 slot 2</b>、<b>stock</b>、<b>more than 500 g</b>、<b>600</b>（500 至 700 g），顺序不限，有无重音均可。</li>
<li><b>保存</b>；<b>恢复为 RFID</b> 清除你输入的内容。</li></ul>
<p class="note">输入时卡片保持不变，即使 U1 发送了新状态。</p></div></div>"""),
 ("4. 磁贴", """
<div class="two">%(tiles)s<div>
<p>料盘图下方有六个磁贴。点击一次打开，再点击一次关闭。</p>
<ul><li><b>热床</b>：热床校准（自选温度，查看热床照片后确认）以及降低热床。</li>
<li><b>摄像头</b>：在面板顶部或底部显示 U1 的摄像头和屏幕，重新启动摄像头，<b>大摄像头画面</b>（进度、顶盖、实时设置、Z 微调）。</li>
<li><b>料盘</b>：“我的料盘”，你的全部库存，按颜色、位置或重量排序，带筛选和提示。</li>
<li><b>历史</b>：最近的打印及缩略图；检查料盘后可<b>重新打印</b>。</li>
<li><b>烘干</b>：选择一个 MMU、温度和时长（1 小时到 7 天；超过 10 小时需 PC 保持开机并打开 OrcaSlicer）。</li>
<li><b>错误</b>：U1 控制台的最新错误。</li></ul></div></div>"""),
 ("5. 打印", """
%(window)s
<p>在 OrcaSlicer 中切片，然后<b>导出</b>或<b>打印</b>：打印窗口随即打开。Bridge 运行<b>你的 U1 的 Preflight</b>（你所用版本的 multiACE 代码）：由 U1 决定，Bridge 显示结果并应用你的选择。</p>
<ul><li>顶部：文件、其耗材和克数；有问题时只显示<b>一条提示</b>（颜色与项目不同、料盘快用完、喷嘴）。</li>
<li>左侧<b>料盘</b>：<b>现在</b>（你的料盘）或 <b>U1 建议</b>（它的布局及换料次数），在同一张图上。<b>把耗材的色块拖到</b>某个料盘上即可强制使用它。</li>
<li><b>选择此布局</b>，然后<b>逐步放置</b>：一次一个动作，<b>已完成</b>，可退回一步。</li></ul>"""),
 ("6. 方案、开始与结束", """
%(window_u1)s
<ul><li>右侧是 <b>U1 选择的方案</b>，每个打印头一条（每次颜色变化就是一次换料）。<b>比较方案</b>：时间、换料、冲刷量以及范围（已装载料盘或所有槽位）。</li>
<li><b>开始时</b>：热床校准（仅打印区域）、每个打印头的流量（PA）、平缓移动到冲刷线、延时摄影、机箱风扇。只有勾选的项目才显示详情。</li>
<li><b>结束时</b>：卸载打印头。<b>打印机设置</b>（折叠，带摘要）：自动续料、灯光、检测。</li>
<li>底部：眼睛（预览）、<b>开始打印</b>以及 ⋯：仅发送不开始、放入 multiACE 队列、在另一台 U1 上打印、引导模式。</li></ul>
<p class="note">打印开始时，U1 会吃掉 G-code。祝它胃口好！</p>"""),
 ("7. 打印头模式", """
<div class="two">%(head)s<div>
<p>在打印头模式下，每个 MMU 供给一个打印头；其他打印头使用<b>侧面送料器</b>。面板<b>每个打印头一列</b>，显示其来源：MMU 及其槽位，或侧面送料器。点击料盘即可打开其卡片，与多色模式相同。</p>
<p>在窗口中，U1 也会给出它的方案（按已装载、优化、按层、少混色）。只有“按已装载”会使用你强制指定的料盘。</p></div></div>"""),
 ("8. 没有 multiACE 的 U1", """
%(noma)s
<ul><li><b>面板</b>：当前打印、摄像头、屏幕、历史以及 4 个打印头。<b>卸载</b> / <b>装载</b>（点击两次）：U1 自带的命令（FEED_AUTO）。装载前先把耗材推入打印头的送料器。打印期间不可用。</li>
<li><b>Bridge 的打印窗口</b>：每种耗材由哪个打印头打印，以及 U1 中装的是什么（同色、不同颜色、不同材料、空打印头），热床和流量校准、延时摄影、结束时卸载、打印机设置，<b>开始</b>或<b>仅发送不开始</b>。</li>
<li>选项<b>“无 multiACE 时也使用 Bridge 的打印窗口”</b>：不勾选时，OrcaSlicer 照常发送。</li></ul>"""),
 ("9. U1 标签页、通知、选项", """
<ul><li><b>“U1”标签页</b>（选项，OrcaSlicer 下次启动时生效）：大摄像头画面，每个打印头一个标签，进度，以及打印结束时带照片的摘要。</li>
<li><b>打印结束时通知我</b>：Windows 和 OrcaSlicer 通知（PC 需保持开机并打开 OrcaSlicer）。</li>
<li><b>选项</b>：你的 U1、语言（7 种）、打印准备、MMU 保护、自动归零、面板、引导模式。</li></ul>
<h3>出问题时</h3>
<ul><li><b>错误</b>（磁贴）：U1 的最新错误。</li>
<li>面板底部的<b>紧急停止</b>（点击两次），然后<b>重启固件</b>。</li>
<li>打印头卡片中的<b>重置</b>：全部卸载并清除 multiACE 的“打印头 → 槽位”记忆。</li>
<li><b>提出改进建议</b>：一个预先填好的 GitHub 页面，由你自己提交。</li></ul>
<h3>致谢</h3><p><b>multiACE 是 decay71 的项目</b>：真正的工作都由他的代码完成。感谢他和 multiACE 的贡献者、OrcaSlicer 团队以及 paxx。免费插件（GPL-3.0），按原样提供，不附带任何保证。github.com/Dragg30000/multiace-bridge · ko-fi.com/dragg</p>
<p class="sig">Dragg 和他的朋友 Claude</p>"""),
]

# ------------------------------------------------------------------------------------------------------------ espagnol
TITLE["es"] = ("Guía de uso", "Plugin de OrcaSlicer 2.5 para la Snapmaker U1 y el multiACE de decay71")
G["es"] = [
 ("cover", None),
 ("1. Instalar y conectar", """
<p>multiACE Bridge es un plugin de OrcaSlicer 2.5 para la Snapmaker U1. Con <b>multiACE</b> (el proyecto de decay71) instalado en la U1, gestiona tus MMU (tus ACE), tus bobinas y la impresión. Sin multiACE, muestra la impresión, la cámara y el historial, carga y descarga los cabezales e imprime igualmente.</p>
<ol><li>En OrcaSlicer: <b>Plugins › Orca Cloud</b>, suscríbete a <b>multiACE Bridge</b> y luego <b>márcalo</b> en Plugins.</li>
<li><b>Ajustes iniciales</b> (primer inicio): el idioma, <b>tus U1</b> (nombre y dirección, botón <b>Probar</b>) y las opciones.</li>
<li>Primera conexión: OrcaSlicer pide acceso a la red de tu U1. Responde <b>Sí</b>, una vez.</li>
<li>El plugin añade el paso <b>«multiACE : envoyer au Preflight»</b> (su nombre en OrcaSlicer) a tus perfiles de proceso de la U1: <b>guarda el perfil</b> para conservarlo.</li>
<li>¿Perdido? El botón <b>Guía</b> abajo del panel abre esta guía.</li></ol>
<p class="note">El plugin nunca hace nada en la U1 por sí solo: cada acción empieza con un clic. Las acciones se ponen en cola, con homing automático si hace falta (opción).</p>"""),
 ("2. El panel", """
<p>El panel está a la derecha de OrcaSlicer. Arriba: el nombre y el estado de la U1, luego Ocultar, <b>Opciones</b> y <b>Actualizar</b>.</p>
<div class="two">%(panel)s<div>
<h3>Impresión en curso</h3><p>Estado, progreso, <b>Pausa</b> / <b>Detener</b> (dos clics para detener) y la <b>cámara en grande</b> en una línea. Debajo: la franja de colores de tu plan con cada cambio, la capa, el tiempo restante y la hora de fin.</p>
<h3>El mapa de bobinas</h3><p>Los 4 cabezales arriba, una fila por MMU. Una línea continua une un cabezal con la bobina cargada; una línea de puntos, con una bobina en cola.</p>
<ul><li><b>El filamento restante, en color</b>: la parte usada de la bobina se ve gris, el color sigue visible.</li>
<li>El <b>número de slot</b> arriba a la derecha, <b>«T2»</b> arriba a la izquierda en la bobina que está en un cabezal.</li>
<li>A la izquierda de cada MMU: humedad, temperatura y <b>Secar</b>.</li></ul>
<h3>Varias U1</h3><p>Hasta 8: una pastilla por U1 y una tarjeta (Pausa, Detener, cámara) para cada otra U1 que imprime.</p></div></div>"""),
 ("3. Editar una bobina", """
<div class="two">%(editor)s<div>
<p><b>Haz clic en una bobina</b>: su ficha se abre con el editor, sin otro botón.</p>
<ul><li>Acciones: <b>Cargar en T1</b>, <b>Cambiar en T1</b>, <b>Descargar</b>, <b>Calibrar el flujo</b> (PA guardado en la bobina).</li>
<li><b>Color</b>: una muestra, o haz clic en el círculo de la ficha para elegir cualquier color.</li>
<li><b>Material</b> y <b>Tipo</b> como botones (PLA, PETG, ABS, ASA, TPU, Otro material; Basic, Matte, Silk, HF, CF), <b>Marca</b>.</li>
<li><b>Resto</b>: un control deslizante o el peso en gramos; <b>Bobina nueva</b> vuelve a poner el peso completo.</li>
<li><b>Bobina</b>: la entrada de la tabla de bobinas de multiACE vinculada a ese slot (peso, PA). La <b>búsqueda</b> entiende: un color en inglés o en francés («yellow», «jaune», «gold»), una marca, <b>#43</b>, <b>mmu 1 slot 2</b>, <b>stock</b>, <b>more than 500 g</b>, <b>600</b> (de 500 a 700 g), en cualquier orden, con o sin acentos.</li>
<li><b>Guardar</b>; <b>Volver al RFID</b> borra lo que has escrito.</li></ul>
<p class="note">La ficha no cambia mientras escribes, aunque la U1 envíe un nuevo estado.</p></div></div>"""),
 ("4. Los mosaicos", """
<div class="two">%(tiles)s<div>
<p>Seis mosaicos bajo el mapa. Un clic abre un mosaico, otro lo cierra.</p>
<ul><li><b>Cama</b>: calibración de la cama (temperatura a elegir, confirmada mirando la foto de la cama) y bajar la cama.</li>
<li><b>Cámara</b>: la cámara y la pantalla de la U1 arriba o abajo del panel, reiniciar la cámara, <b>Cámara en grande</b> (progreso, tapa, ajustes en directo, babystep Z).</li>
<li><b>Bobinas</b>: «Mis bobinas», todo tu stock ordenado por color, ubicación o peso, con filtros y avisos.</li>
<li><b>Historial</b>: tus impresiones recientes con miniatura; <b>Reimprimir</b> una vez comprobadas las bobinas.</li>
<li><b>Secado</b>: un MMU, su temperatura y su duración (de 1 h a 7 días; a partir de 10 h el PC se queda encendido con OrcaSlicer abierto).</li>
<li><b>Errores</b>: los últimos errores de la consola de la U1.</li></ul></div></div>"""),
 ("5. Imprimir", """
%(window)s
<p>Lamina en OrcaSlicer, luego <b>Exportar</b> o <b>Imprimir</b>: se abre la ventana de impresión. Bridge ejecuta <b>el Preflight de tu U1</b> (el código multiACE de tu versión): la U1 decide, Bridge lo muestra y aplica tus elecciones.</p>
<ul><li>Arriba: el archivo, sus filamentos y gramos; <b>un solo aviso</b> cuando algo no cuadra (color distinto del proyecto, bobina casi vacía, boquilla).</li>
<li>A la izquierda, <b>Bobinas</b>: <b>Ahora</b> (tus bobinas) o <b>Propuesta de la U1</b> (su disposición, con el número de cambios), en el mismo mapa. <b>Arrastra la pastilla de un filamento</b> sobre una bobina para imponerla.</li>
<li><b>Elegir esta disposición</b>, luego <b>Colocar paso a paso</b>: un gesto a la vez, <b>hecho</b>, un gesto atrás.</li></ul>"""),
 ("6. Plan, inicio y final", """
%(window_u1)s
<ul><li>A la derecha, <b>el plan elegido por la U1</b>, una barra por cabezal (cada cambio de color es un cambio de bobina). <b>Comparar los planes</b>: tiempo, cambios, purga y el alcance (Bobinas cargadas o Todos los slots).</li>
<li><b>Al inicio</b>: calibración de la cama (en la zona impresa), flujo (PA) por cabezal, desplazamiento suave hasta la purga, timelapse, ventiladores de la tapa. Los detalles solo aparecen con la casilla marcada.</li>
<li><b>Al final</b>: descargar los cabezales. <b>Ajustes de la impresora</b> (plegados, con un resumen): auto-refill, luz, detecciones.</li>
<li>Abajo: el ojo (vista previa), <b>Iniciar la impresión</b> y ⋯: Enviar sin iniciar, Poner en la cola de multiACE, Imprimir en otra U1, Modo guiado.</li></ul>
<p class="note">Cuando empieza la impresión, la U1 se come el G-code. ¡Buen provecho!</p>"""),
 ("7. Modo cabezal", """
<div class="two">%(head)s<div>
<p>En modo cabezal, cada MMU alimenta un cabezal; los demás cabezales tienen un <b>alimentador lateral</b>. El panel muestra <b>una columna por cabezal</b> con su fuente: el MMU y sus slots, o el alimentador lateral. Haz clic en una bobina para abrir su ficha, como en modo multi.</p>
<p>En la ventana, la U1 también propone sus planes (Como cargado, Optimizado, Por capa, menos mezclas). Solo «Como cargado» usa las bobinas que impones.</p></div></div>"""),
 ("8. U1 sin multiACE", """
%(noma)s
<ul><li><b>Panel</b>: la impresión en curso, la cámara, la pantalla, el historial y los 4 cabezales. <b>Descargar</b> / <b>Cargar</b> (dos clics): el comando propio de la U1 (FEED_AUTO). Para cargar, empuja primero el filamento en el alimentador del cabezal. No durante una impresión.</li>
<li><b>Ventana de impresión de Bridge</b>: el cabezal que imprime cada filamento y lo que la U1 tiene en él (mismo color, otro color, otro material, cabezal vacío), calibración de la cama y del flujo, timelapse, descarga al final, ajustes de la impresora, <b>Iniciar</b> o <b>Enviar sin iniciar</b>.</li>
<li>Opción <b>«Ventana de impresión de Bridge también sin multiACE»</b>: desmarcada, OrcaSlicer envía como siempre.</li></ul>"""),
 ("9. Pestaña U1, notificaciones, opciones", """
<ul><li><b>Pestaña «U1»</b> (opción, en el siguiente inicio de OrcaSlicer): la cámara en grande con una etiqueta por cabezal, el progreso y el resumen de fin de impresión con foto.</li>
<li><b>Avisarme al final de la impresión</b>: notificación de Windows y de OrcaSlicer (el PC se queda encendido con OrcaSlicer abierto).</li>
<li><b>Opciones</b>: tus U1, el idioma (7 idiomas), la preparación de la impresión, la protección de los MMU, el homing automático, el panel, el modo guiado.</li></ul>
<h3>Si algo va mal</h3>
<ul><li><b>Errores</b> (mosaico): los últimos errores de la U1.</li>
<li><b>Parada de emergencia</b> abajo del panel (dos clics), luego <b>Reiniciar el firmware</b>.</li>
<li><b>Restablecer</b> en la ficha de un cabezal: descargar todo y borrar la memoria cabezal → slot de multiACE.</li>
<li><b>Proponer una mejora</b>: una página de GitHub ya rellenada, que envías tú.</li></ul>
<h3>Gracias</h3><p><b>multiACE es el proyecto de decay71</b>: su código hace todo el trabajo real. Gracias a él y a los colaboradores de multiACE, al equipo de OrcaSlicer y a paxx. Plugin gratuito (GPL-3.0), proporcionado tal cual, sin ninguna garantía. github.com/Dragg30000/multiace-bridge · ko-fi.com/dragg</p>
<p class="sig">Dragg con su amigo Claude</p>"""),
]

# ------------------------------------------------------------------------------------------------------------ italien
TITLE["it"] = ("Guida all’uso", "Plugin di OrcaSlicer 2.5 per la Snapmaker U1 e il multiACE di decay71")
G["it"] = [
 ("cover", None),
 ("1. Installare e collegare", """
<p>multiACE Bridge è un plugin di OrcaSlicer 2.5 per la Snapmaker U1. Con <b>multiACE</b> (il progetto di decay71) installato sulla U1, gestisce i tuoi MMU (i tuoi ACE), le tue bobine e la stampa. Senza multiACE, mostra la stampa, la videocamera e la cronologia, carica e scarica le testine e stampa lo stesso.</p>
<ol><li>In OrcaSlicer: <b>Plugin › Orca Cloud</b>, iscriviti a <b>multiACE Bridge</b>, poi <b>spuntalo</b> nei Plugin.</li>
<li><b>Impostazioni iniziali</b> (primo avvio): la lingua, <b>le tue U1</b> (nome e indirizzo, pulsante <b>Prova</b>) e le opzioni.</li>
<li>Prima connessione: OrcaSlicer chiede l’accesso di rete alla tua U1. Rispondi <b>Sì</b>, una volta.</li>
<li>Il plugin aggiunge il passaggio <b>«multiACE : envoyer au Preflight»</b> (il suo nome in OrcaSlicer) ai tuoi profili di processo della U1: <b>salva il profilo</b> per mantenerlo.</li>
<li>Ti sei perso? Il pulsante <b>Guida</b> in fondo al pannello apre questa guida.</li></ol>
<p class="note">Il plugin non fa mai nulla da solo sulla U1: ogni azione parte da un clic. Le azioni vanno in coda, con homing automatico se serve (opzione).</p>"""),
 ("2. Il pannello", """
<p>Il pannello si trova a destra di OrcaSlicer. In alto: il nome e lo stato della U1, poi Nascondi, <b>Opzioni</b> e <b>Aggiorna</b>.</p>
<div class="two">%(panel)s<div>
<h3>Stampa in corso</h3><p>Stato, avanzamento, <b>Pausa</b> / <b>Ferma</b> (due clic per fermare) e la <b>videocamera in grande</b> su una riga. Sotto: la striscia di colori del tuo piano con ogni cambio, lo strato, il tempo rimanente e l’ora di fine.</p>
<h3>La mappa delle bobine</h3><p>Le 4 testine in alto, una riga per MMU. Una linea continua collega una testina alla bobina caricata, una tratteggiata a una bobina in coda.</p>
<ul><li><b>Il filamento residuo, a colori</b>: la parte usata della bobina è grigia, il colore resta visibile.</li>
<li>Il <b>numero di slot</b> in alto a destra, <b>«T2»</b> in alto a sinistra sulla bobina che è in una testina.</li>
<li>A sinistra di ogni MMU: umidità, temperatura e <b>Asciuga</b>.</li></ul>
<h3>Più U1</h3><p>Fino a 8: un’etichetta per U1 e una scheda (Pausa, Ferma, videocamera) per ogni altra U1 che stampa.</p></div></div>"""),
 ("3. Modificare una bobina", """
<div class="two">%(editor)s<div>
<p><b>Clicca su una bobina</b>: la sua scheda si apre con l’editor, senza altri pulsanti.</p>
<ul><li>Azioni: <b>Carica in T1</b>, <b>Scambia in T1</b>, <b>Scarica</b>, <b>Calibra il flusso</b> (PA salvato sulla bobina).</li>
<li><b>Colore</b>: un campione, oppure clicca sul cerchio della scheda per scegliere qualsiasi colore.</li>
<li><b>Materiale</b> e <b>Tipo</b> come pulsanti (PLA, PETG, ABS, ASA, TPU, Altro materiale; Basic, Matte, Silk, HF, CF), <b>Marca</b>.</li>
<li><b>Resto</b>: un cursore o il peso in grammi; <b>Bobina nuova</b> rimette il peso pieno.</li>
<li><b>Bobina</b>: la voce della tabella bobine di multiACE collegata a quello slot (peso, PA). La <b>ricerca</b> capisce: un colore in inglese o in francese («yellow», «jaune», «gold»), una marca, <b>#43</b>, <b>mmu 1 slot 2</b>, <b>stock</b>, <b>more than 500 g</b>, <b>600</b> (da 500 a 700 g), in qualsiasi ordine, con o senza accenti.</li>
<li><b>Salva</b>; <b>Torna all’RFID</b> cancella ciò che hai scritto.</li></ul>
<p class="note">La scheda resta com’è mentre scrivi, anche quando la U1 invia un nuovo stato.</p></div></div>"""),
 ("4. I riquadri", """
<div class="two">%(tiles)s<div>
<p>Sei riquadri sotto la mappa. Un clic apre un riquadro, un altro lo chiude.</p>
<ul><li><b>Piatto</b>: calibrazione del piatto (temperatura a scelta, confermata guardando la foto del piatto) e abbassamento del piatto.</li>
<li><b>Videocamera</b>: la videocamera e lo schermo della U1 in alto o in basso nel pannello, riavvio della videocamera, <b>Videocamera in grande</b> (avanzamento, coperchio, impostazioni dal vivo, babystep Z).</li>
<li><b>Bobine</b>: «Le mie bobine», tutto il tuo magazzino ordinato per colore, posizione o peso, con filtri e avvisi.</li>
<li><b>Cronologia</b>: le tue stampe recenti con miniatura; <b>Ristampa</b> dopo aver controllato le bobine.</li>
<li><b>Essiccazione</b>: un MMU, la sua temperatura e la durata (da 1 h a 7 giorni; oltre 10 h il PC resta acceso con OrcaSlicer aperto).</li>
<li><b>Errori</b>: gli ultimi errori della console della U1.</li></ul></div></div>"""),
 ("5. Stampare", """
%(window)s
<p>Fai lo slicing in OrcaSlicer, poi <b>Esporta</b> o <b>Stampa</b>: si apre la finestra di stampa. Bridge esegue <b>il Preflight della tua U1</b> (il codice multiACE della tua versione): la U1 decide, Bridge lo mostra e applica le tue scelte.</p>
<ul><li>In alto: il file, i suoi filamenti e i grammi; <b>un solo avviso</b> quando qualcosa non va (colore diverso dal progetto, bobina quasi vuota, ugello).</li>
<li>A sinistra, <b>Bobine</b>: <b>Ora</b> (le tue bobine) o <b>Proposta dalla U1</b> (la sua disposizione, con il numero di cambi), sulla stessa mappa. <b>Trascina l’etichetta di un filamento</b> su una bobina per imporla.</li>
<li><b>Scegli questa disposizione</b>, poi <b>Posiziona passo passo</b>: un gesto alla volta, <b>fatto</b>, un gesto indietro.</li></ul>"""),
 ("6. Piano, avvio e fine", """
%(window_u1)s
<ul><li>A destra, <b>il piano scelto dalla U1</b>, una barra per testina (ogni cambio di colore è un cambio di bobina). <b>Confronta i piani</b>: tempo, cambi, spurgo e l’ambito (Bobine caricate o Tutti gli slot).</li>
<li><b>All’avvio</b>: calibrazione del piatto (sulla zona stampata), flusso (PA) per testina, spostamento morbido verso lo spurgo, timelapse, ventole del coperchio. I dettagli compaiono solo con la casella spuntata.</li>
<li><b>Alla fine</b>: scaricare le testine. <b>Impostazioni della stampante</b> (ripiegate, con un riepilogo): auto-refill, luce, rilevamenti.</li>
<li>In basso: l’occhio (anteprima), <b>Avvia la stampa</b> e ⋯: Invia senza avviare, Metti nella coda multiACE, Stampa su un’altra U1, Modalità guidata.</li></ul>
<p class="note">Quando parte la stampa, la U1 si mangia il G-code. Buon appetito!</p>"""),
 ("7. Modalità testina", """
<div class="two">%(head)s<div>
<p>In modalità testina, ogni MMU alimenta una testina; le altre testine hanno un <b>alimentatore laterale</b>. Il pannello mostra <b>una colonna per testina</b> con la sua fonte: il MMU e i suoi slot, o l’alimentatore laterale. Clicca su una bobina per aprire la sua scheda, come in modalità multi.</p>
<p>Nella finestra, anche la U1 propone i suoi piani (Come caricato, Ottimizzato, Per strato, meno miscele). Solo «Come caricato» usa le bobine che imponi.</p></div></div>"""),
 ("8. U1 senza multiACE", """
%(noma)s
<ul><li><b>Pannello</b>: la stampa in corso, la videocamera, lo schermo, la cronologia e le 4 testine. <b>Scarica</b> / <b>Carica</b> (due clic): il comando della U1 stessa (FEED_AUTO). Per caricare, spingi prima il filamento nell’alimentatore della testina. Non durante una stampa.</li>
<li><b>Finestra di stampa di Bridge</b>: la testina che stampa ogni filamento e cosa contiene la U1 (stesso colore, altro colore, altro materiale, testina vuota), calibrazione del piatto e del flusso, timelapse, scarico alla fine, impostazioni della stampante, <b>Avvia</b> o <b>Invia senza avviare</b>.</li>
<li>Opzione <b>«Finestra di stampa di Bridge anche senza multiACE»</b>: se non spuntata, OrcaSlicer invia come al solito.</li></ul>"""),
 ("9. Scheda U1, notifiche, opzioni", """
<ul><li><b>Scheda «U1»</b> (opzione, al prossimo avvio di OrcaSlicer): la videocamera in grande con un’etichetta per testina, l’avanzamento e il riepilogo di fine stampa con foto.</li>
<li><b>Avvisami alla fine della stampa</b>: notifica di Windows e di OrcaSlicer (il PC resta acceso con OrcaSlicer aperto).</li>
<li><b>Opzioni</b>: le tue U1, la lingua (7 lingue), la preparazione della stampa, la protezione dei MMU, l’homing automatico, il pannello, la modalità guidata.</li></ul>
<h3>Se qualcosa va storto</h3>
<ul><li><b>Errori</b> (riquadro): gli ultimi errori della U1.</li>
<li><b>Arresto di emergenza</b> in fondo al pannello (due clic), poi <b>Riavvia il firmware</b>.</li>
<li><b>Azzera</b> nella scheda di una testina: scarica tutto e cancella la memoria testina → slot di multiACE.</li>
<li><b>Proponi un miglioramento</b>: una pagina GitHub già compilata, che invii tu.</li></ul>
<h3>Grazie</h3><p><b>multiACE è il progetto di decay71</b>: il suo codice fa tutto il lavoro vero. Grazie a lui e ai contributori di multiACE, al team di OrcaSlicer e a paxx. Plugin gratuito (GPL-3.0), fornito così com’è, senza alcuna garanzia. github.com/Dragg30000/multiace-bridge · ko-fi.com/dragg</p>
<p class="sig">Dragg con il suo amico Claude</p>"""),
]

# ------------------------------------------------------------------------------------------------------------ japonais
TITLE["ja"] = ("ユーザーガイド", "Snapmaker U1 と decay71 の multiACE のための OrcaSlicer 2.5 プラグイン")
G["ja"] = [
 ("cover", None),
 ("1. インストールと接続", """
<p>multiACE Bridge は Snapmaker U1 用の OrcaSlicer 2.5 プラグインです。U1 に <b>multiACE</b>（decay71 のプロジェクト）が入っていれば、MMU（ACE）、スプール、印刷を管理します。multiACE がなくても、印刷状況、カメラ、履歴を表示し、ヘッドのロードとアンロードを行い、印刷もできます。</p>
<ol><li>OrcaSlicer で：<b>プラグイン › Orca Cloud</b> から <b>multiACE Bridge</b> を購読し、プラグイン一覧で<b>チェック</b>を入れます。</li>
<li><b>初期設定</b>（初回起動時）：言語、<b>あなたの U1</b>（名前とアドレス、<b>テスト</b>ボタン）、オプション。</li>
<li>初回接続：OrcaSlicer が U1 へのネットワークアクセスを求めます。一度だけ<b>はい</b>と答えてください。</li>
<li>プラグインは U1 のプロセスプリセットに <b>「multiACE : envoyer au Preflight」</b>（OrcaSlicer での名前）というステップを追加します。残すには<b>プリセットを保存</b>してください。</li>
<li>迷ったら？パネル下部の<b>ガイド</b>ボタンでこのガイドが開きます。</li></ol>
<p class="note">プラグインが勝手に U1 を動かすことはありません。すべての操作はクリックから始まります。操作はキューに入り、必要に応じて自動ホーミングします（オプション）。</p>"""),
 ("2. パネル", """
<p>パネルは OrcaSlicer の右側にあります。上部：U1 の名前と状態、そして非表示、<b>オプション</b>、<b>更新</b>。</p>
<div class="two">%(panel)s<div>
<h3>印刷中</h3><p>状態、進捗、<b>一時停止</b> / <b>停止</b>（停止は 2 回クリック）、<b>カメラを大きく表示</b>が 1 行に並びます。その下：プランのカラーバー（交換ごと）、レイヤー、残り時間、終了時刻。</p>
<h3>スプールマップ</h3><p>上に 4 つのヘッド、MMU ごとに 1 行。実線はヘッドとロード済みスプールを、点線はキュー中のスプールを結びます。</p>
<ul><li><b>残りのフィラメントをカラーで</b>：使った部分はグレーになり、色はそのまま見えます。</li>
<li>右上に<b>スロット番号</b>、ヘッドに入っているスプールの左上に <b>「T2」</b>。</li>
<li>各 MMU の左：湿度、温度、<b>乾燥</b>。</li></ul>
<h3>複数の U1</h3><p>最大 8 台：U1 ごとにチップがあり、印刷中の他の U1 にはカード（一時停止、停止、カメラ）が表示されます。</p></div></div>"""),
 ("3. スプールを編集する", """
<div class="two">%(editor)s<div>
<p><b>スプールをクリック</b>：他のボタンなしで、カードがエディター付きで開きます。</p>
<ul><li>操作：<b>T1 にロード</b>、<b>T1 で交換</b>、<b>アンロード</b>、<b>流量をキャリブレーション</b>（PA はスプールに保存）。</li>
<li><b>色</b>：色見本、またはカードの円をクリックして任意の色を選択。</li>
<li><b>素材</b>と<b>タイプ</b>はボタン（PLA、PETG、ABS、ASA、TPU、その他の材料；Basic、Matte、Silk、HF、CF）、<b>ブランド</b>。</li>
<li><b>残り</b>：スライダーまたはグラム単位の重さ。<b>新しいスプール</b>で満量に戻します。</li>
<li><b>スプール</b>：このスロットに紐づく multiACE スプール表の項目（重さ、PA）。<b>検索</b>は次を理解します：英語またはフランス語の色（「yellow」「jaune」「gold」）、ブランド、<b>#43</b>、<b>mmu 1 slot 2</b>、<b>stock</b>、<b>more than 500 g</b>、<b>600</b>（500〜700 g）。順序は自由、アクセントの有無も問いません。</li>
<li><b>保存</b>。<b>RFID に戻す</b>で入力内容を消去します。</li></ul>
<p class="note">入力中は、U1 から新しい状態が届いてもカードはそのままです。</p></div></div>"""),
 ("4. タイル", """
<div class="two">%(tiles)s<div>
<p>マップの下に 6 つのタイル。1 回のクリックで開き、もう 1 回で閉じます。</p>
<ul><li><b>ベッド</b>：ベッドキャリブレーション（温度は自由、ベッドの写真を見て確認）とベッドを下げる。</li>
<li><b>カメラ</b>：U1 のカメラと画面をパネルの上か下に表示、カメラの再起動、<b>カメラを大きく表示</b>（進捗、上部カバー、ライブ設定、Z ベビーステップ）。</li>
<li><b>スプール</b>：「マイスプール」、全在庫を色・場所・重さで並べ替え、フィルターと注意付き。</li>
<li><b>履歴</b>：最近の印刷とサムネイル。スプールを確認したら<b>再印刷</b>。</li>
<li><b>乾燥</b>：MMU、温度、時間（1 時間〜7 日。10 時間を超える場合は PC を OrcaSlicer を開いたまま起動しておく）。</li>
<li><b>エラー</b>：U1 のコンソールの最新エラー。</li></ul></div></div>"""),
 ("5. 印刷する", """
%(window)s
<p>OrcaSlicer でスライスし、<b>エクスポート</b>または<b>印刷</b>：印刷ウィンドウが開きます。Bridge は<b>あなたの U1 の Preflight</b>（お使いの multiACE のコード）を実行します。U1 が決め、Bridge が表示してあなたの選択を適用します。</p>
<ul><li>上部：ファイル、そのフィラメントとグラム数。問題があるときは<b>注意を 1 つだけ</b>表示（プロジェクトと違う色、ほぼ空のスプール、ノズル）。</li>
<li>左の<b>スプール</b>：<b>現在</b>（あなたのスプール）または <b>U1 の提案</b>（交換回数付きの配置）を同じマップで。<b>フィラメントのチップをドラッグ</b>してスプールに置くと、そのスプールを指定できます。</li>
<li><b>この配置を選択</b>、そして<b>ステップごとに配置</b>：一度に 1 つの作業、<b>完了</b>、1 つ戻る。</li></ul>"""),
 ("6. プラン、開始と終了", """
%(window_u1)s
<ul><li>右側は <b>U1 が選んだプラン</b>、ヘッドごとに 1 本のバー（色が変わるたびに交換）。<b>プランを比較</b>：時間、交換、パージ量、範囲（ロード済みスプール またはすべてのスロット）。</li>
<li><b>開始時</b>：ベッドキャリブレーション（印刷範囲）、ヘッドごとの流量（PA）、パージ位置へのやさしい移動、タイムラプス、エンクロージャーファン。詳細はチェックしたときだけ表示されます。</li>
<li><b>終了時</b>：ヘッドをアンロード。<b>プリンター設定</b>（折りたたみ、概要付き）：自動補充、ライト、検出。</li>
<li>下部：目（プレビュー）、<b>印刷を開始</b>、⋯：開始せずに送信、multiACE キューに入れる、別の U1 で印刷、ガイドモード。</li></ul>
<p class="note">印刷が始まると、U1 は G-code を食べます。いただきます！</p>"""),
 ("7. ヘッドモード", """
<div class="two">%(head)s<div>
<p>ヘッドモードでは、各 MMU が 1 つのヘッドに供給し、他のヘッドは<b>サイドフィーダー</b>を使います。パネルは<b>ヘッドごとに 1 列</b>で、その供給元（MMU とそのスロット、またはサイドフィーダー）を表示します。スプールをクリックするとカードが開くのはマルチモードと同じです。</p>
<p>ウィンドウでは U1 もプランを提案します（ロード済みのまま、最適化、レイヤーごと、混色を減らす）。指定したスプールを使うのは「ロード済みのまま」だけです。</p></div></div>"""),
 ("8. multiACE なしの U1", """
%(noma)s
<ul><li><b>パネル</b>：印刷中の状態、カメラ、画面、履歴、4 つのヘッド。<b>アンロード</b> / <b>ロード</b>（2 回クリック）：U1 自身のコマンド（FEED_AUTO）。ロードするには、先にフィラメントをヘッドのフィーダーに押し込みます。印刷中は使えません。</li>
<li><b>Bridge の印刷ウィンドウ</b>：各フィラメントを印刷するヘッドと、U1 にいま入っているもの（同じ色、別の色、別の材料、空のヘッド）、ベッドと流量のキャリブレーション、タイムラプス、終了時のアンロード、プリンター設定、<b>開始</b>または<b>開始せずに送信</b>。</li>
<li>オプション<b>「multiACE なしでも Bridge の印刷ウィンドウを使う」</b>：オフなら、OrcaSlicer はいつもどおり送信します。</li></ul>"""),
 ("9. U1 タブ、通知、オプション", """
<ul><li><b>「U1」タブ</b>（オプション、OrcaSlicer の次回起動時）：ヘッドごとのラベル付きの大きなカメラ、進捗、写真付きの印刷終了の概要。</li>
<li><b>印刷終了時に通知</b>：Windows と OrcaSlicer の通知（PC は OrcaSlicer を開いたまま起動しておく）。</li>
<li><b>オプション</b>：あなたの U1、言語（7 言語）、印刷の準備、MMU の保護、自動ホーミング、パネル、ガイドモード。</li></ul>
<h3>うまくいかないときは</h3>
<ul><li><b>エラー</b>（タイル）：U1 の最新エラー。</li>
<li>パネル下部の<b>緊急停止</b>（2 回クリック）、その後<b>ファームウェアを再起動</b>。</li>
<li>ヘッドのカードの<b>リセット</b>：すべてアンロードし、multiACE の「ヘッド → スロット」の記憶を消去。</li>
<li><b>改善を提案</b>：入力済みの GitHub ページを、あなた自身が送信します。</li></ul>
<h3>ありがとう</h3><p><b>multiACE は decay71 のプロジェクトです</b>。本当の仕事はすべて彼のコードが行っています。彼と multiACE の貢献者、OrcaSlicer チーム、paxx に感謝します。無料のプラグイン（GPL-3.0）、現状のまま提供され、一切の保証はありません。github.com/Dragg30000/multiace-bridge · ko-fi.com/dragg</p>
<p class="sig">Dragg と友だちの Claude</p>"""),
]
