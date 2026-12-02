# -*- coding: utf-8 -*-
from pathlib import Path
from urllib.parse import quote, urlparse
from html import escape
import json
root=Path(__file__).resolve().parents[1]/'dist'
favicon='data:image/svg+xml,'+quote('<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 64 64"><rect width="64" height="64" rx="15" fill="#2258b5"/><text x="32" y="43" text-anchor="middle" font-family="Arial" font-size="34" font-weight="bold" fill="white">N</text></svg>')
sifrilo_config = json.loads((Path(__file__).parent / 'sifrilo.json').read_text())
store_urls = {
    'treasuretales': 'https://apps.apple.com/il/app/treasuretales/id6809154239',
    'anywarranty': 'https://apps.apple.com/app/id1369567965',
    'ibudgetpro': 'https://apps.apple.com/app/id688098852',
    'sifrilo': sifrilo_config.get('app_store_url', ''),
    'babysafedrive': 'https://apps.apple.com/app/id922299518',
    'loveball': 'https://apps.apple.com/app/id455537051',
    'pristinedisk-ios': 'https://apps.apple.com/app/id6830861184',
}


def store_link(app, label, css_class='button'):
    url = store_urls.get(app)
    if not url:
        return ''
    parsed = urlparse(url)
    if parsed.scheme != 'https' or parsed.netloc != 'apps.apple.com':
        raise ValueError(f'{app} App Store URL must be an https://apps.apple.com link')
    return f'<a class="{css_class}" href="{escape(url, quote=True)}">{label}</a>'


def page(route,title,desc,content,lang="en"):
    app_favicon="@/assets/sifrilo/icon.png" if route.startswith("sifrilo") else favicon
    if route.split("/")[0] == "ibudgetpro-ai":
        app_favicon="@/assets/ibudgetpro-ai/icon.png"
    if route in {"ibudgetpro", "ibudgetpro/he", "ibudgetpro/privacy"}:
        app_favicon="@/assets/expense-manager/icon.png"
    if route.startswith("loveball"):
        app_favicon="@/assets/loveball/icon.png"
    if route.startswith("pristinedisk"):
        app_favicon="@/assets/pristinedisk/icon.png"
    if route.startswith("pristinedisk-ios"):
        app_favicon="@/assets/pristinedisk-ios/icon.png"
    if route.startswith("treasuretales"):
        app_favicon="@/assets/treasuretales/icon.png"
    if route.startswith("babysafedrive"):
        app_favicon="@/assets/babysafedrive/icon.png"
    if route.startswith('sifrilo'):
        parts=route.split('/')
        suffix='/'.join(parts[2:] if lang=='he' else parts[1:])
        he='sifrilo/he/'+(suffix+'/' if suffix else '')
        en='sifrilo/'+(suffix+'/' if suffix else '')
        switch=f'<nav class="language-switch" aria-label="Language / שפה" dir="ltr"><a href="@/{he}" lang="he" hreflang="he"'+(' aria-current="page"' if lang=='he' else '')+f'>עברית</a><a href="@/{en}" lang="en" hreflang="en"'+(' aria-current="page"' if lang=='en' else '')+'>English</a></nav>'
        end=content.index('>')+1
        content=content[:end]+switch+content[end:]
    depth=len(route.strip('/').split('/')) if route else 0
    base='../'*depth or './'
    app_favicon=app_favicon.replace("@/",base)
    app = route.split('/')[0]
    label = 'להורדה ב־App Store' if lang == 'he' else 'Download on the App Store'
    if '{{APP_STORE_ACTION}}' in content:
        css_class = 'tt-primary' if app == 'treasuretales' else 'button'
        content = content.replace('{{APP_STORE_ACTION}}', store_link(app, label, css_class))
    for slug in store_urls:
        marker = '{{APP_STORE:' + slug + '}}'
        if marker in content:
            content = content.replace(marker, store_link(slug, 'App Store', 'button secondary'))
    content=content.replace('@/',base)
    footer_links = '<a href="mailto:netanelvision@gmail.com">Support</a>'
    direction = 'rtl' if lang == 'he' else 'ltr'
    if app and app != '404':
        localized_path = '/he' if lang == 'he' and app in {'sifrilo', 'treasuretales'} else ''
        app_base = f'{base}{app}{localized_path}/'
        privacy_label, support_label = ('מדיניות פרטיות', 'תמיכה') if lang == 'he' else ('Privacy', 'Support')
        support_url = f'{app_base}support/index.html'
        if app == 'anywarranty':
            support_url = 'mailto:netanelvision@gmail.com?subject=Any.Warranty%20Support'
        elif app == 'ibudgetpro':
            support_url = 'mailto:netanelvision@gmail.com?subject=iBudgetPro%20Support'
        footer_links = f'<a href="{app_base}privacy/index.html">{privacy_label}</a><a href="{support_url}">{support_label}</a>'
    footer = f'<footer dir="{direction}"><span>© 2026 NetanelVision</span><div>{footer_links}</div></footer>'
    body_attributes = ' class="ibudgetpro-ai-page"' if route == 'ibudgetpro-ai' else ''
    alternate_links = ''
    apps_label, contact_label, skip_label = 'Apps', 'Contact', 'Skip to content'
    if route in {'ibudgetpro', 'ibudgetpro/he'}:
        body_attributes = f' class="expense-manager-page" dir="{direction}"'
        alternate_links = f'<link rel="alternate" hreflang="en" href="{base}ibudgetpro/"><link rel="alternate" hreflang="he" href="{base}ibudgetpro/he/">'
        if lang == 'he':
            apps_label, contact_label, skip_label = 'אפליקציות', 'יצירת קשר', 'דילוג לתוכן'
    out=root/route;out.mkdir(parents=True,exist_ok=True)
    (out/'index.html').write_text(f'''<!doctype html><html lang="{lang}"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width, initial-scale=1"><title>{title}</title><meta name="description" content="{desc}"><link rel="icon" href="{app_favicon}"><link rel="stylesheet" href="{base}assets/style.css">{alternate_links}</head><body{body_attributes}><a class="skip" href="#main">{skip_label}</a><header><a class="brand" href="{base}">Netanel<span>Vision</span></a><nav aria-label="Main"><a href="{base}">{apps_label}</a><a href="mailto:netanelvision@gmail.com">{contact_label}</a></nav></header>{content}{footer}</body></html>''')
page('', 'NetanelVision — Apps for everyday life','Explore TreasureTales, Any.Warranty, iBudgetPro, iBudgetProAi, Sifrilo, BabySafeDrive+, Pristine Disk and LOVE BALL by NetanelVision.', '''<main id="main"><section class="intro"><div class="eyebrow">Independent apps. Everyday usefulness.</div><h1>A little more order.<br>A lot less effort.</h1><p class="lead">Thoughtful apps from NetanelVision, built to make the everyday easier.</p></section><article class="app-card treasure-card"><div class="card-copy"><div class="eyebrow">Our apps / 01 · iPhone</div><h2>TreasureTales</h2><p class="lead">Every place hides a story.</p><p>An interactive treasure hunt with maps, clues and augmented reality characters. Join a hunt or create your own and invite family and friends with a code.</p><div class="app-card-actions"><a class="button" href="@/treasuretales/">Explore TreasureTales</a> {{APP_STORE:treasuretales}}</div><p class="meta"><a href="@/treasuretales/privacy/">Privacy</a> · <a href="@/treasuretales/support/">Support</a> · <a href="@/treasuretales/he/" hreflang="he">Hebrew</a></p></div><div class="art treasure-art"><img src="@/assets/treasuretales/icon.png" alt="TreasureTales app icon" width="512" height="512"></div></article><article class="app-card"><div class="card-copy"><div class="eyebrow">Our apps / 02</div><h2>Any.Warranty</h2><p class="lead">Your receipts and warranties.<br>Right where you need them.</p><p>Keep purchase details, documents, and warranty dates together on your iPhone.</p><div class="app-card-actions"><a class="button" href="@/anywarranty/">Explore Any.Warranty</a> {{APP_STORE:anywarranty}}</div></div><div class="art"><img src="@/assets/anywarranty.png" alt="Any.Warranty app icon" width="1024" height="1024"></div></article><article class="app-card expense-card"><div class="card-copy"><div class="eyebrow">Our apps / 03</div><h2>iBudgetPro</h2><p class="lead">Your household finances at a glance.</p><p>Track income, expenses and savings. Keep receipts close, explore your spending and plan your household budget.</p><div class="app-card-actions"><a class="button" href="@/ibudgetpro/">Explore iBudgetPro</a> {{APP_STORE:ibudgetpro}}</div></div><div class="art expense-art"><img src="@/assets/expense-manager/icon.png" alt="iBudgetPro app icon" width="1024" height="1024"></div></article><article class="app-card"><div class="card-copy"><div class="eyebrow">Our apps / 04</div><h2>Sifrilo</h2><p class="lead">Math, words, and small wins.</p><p>Math, spelling and letter practice in Hebrew and English. Small steps, personal rewards and encouragement for growing learners.</p><div class="app-card-actions"><a class="button" href="@/sifrilo/">Explore Sifrilo</a> {{APP_STORE:sifrilo}}</div><p class="meta"><a href="@/sifrilo/privacy/">Privacy</a> · <a href="@/sifrilo/support/">Support</a></p></div><div class="art sifrilo-art"><img src="@/assets/sifrilo/icon.png" alt="Sifrilo app icon" width="1024" height="1024"></div></article><article class="app-card"><div class="card-copy"><div class="eyebrow">Our apps / 05</div><h2>BabySafeDrive+</h2><p class="lead">A reminder to check.<br>Every time you stop.</p><p>Driving and scheduled reminders that help parents remember to check their child before leaving the car.</p><div class="app-card-actions"><a class="button" href="@/babysafedrive/">Explore BabySafeDrive+</a> {{APP_STORE:babysafedrive}}</div><p class="meta"><a href="@/babysafedrive/privacy/">Privacy</a> · <a href="@/babysafedrive/support/">Support</a></p></div><div class="art baby-art"><img src="@/assets/babysafedrive/icon.png" alt="BabySafeDrive+ app icon" width="1024" height="1024"></div></article><article class="app-card"><div class="card-copy"><div class="eyebrow">Our apps / 06 · macOS</div><h2>Pristine Disk</h2><p class="lead">Make room for what matters.</p><p>Find storage clutter and review what to clean. Built for developers, with tools for build output, debug files, project dependencies and caches.</p><div class="app-card-actions"><a class="button" href="@/pristinedisk/">Explore Pristine Disk</a></div><p class="meta"><a href="@/pristinedisk/privacy/">Privacy</a> · <a href="@/pristinedisk/support/">Support</a></p></div><div class="art pristine-art"><img src="@/assets/pristinedisk/icon.png" alt="Pristine Disk app icon" width="1024" height="1024"></div></article><article class="app-card loveball-card"><div class="card-copy"><div class="eyebrow">Our apps / 07 · iPhone &amp; iPad</div><h2>LOVE BALL</h2><p class="lead">Discover your cosmic spark.</p><p>Two birth dates, a glowing crystal ball, and a playful numerology reading. A romantic moment with a little mystical magic.</p><div class="app-card-actions"><a class="button" href="@/loveball/">Explore LOVE BALL</a> {{APP_STORE:loveball}}</div><p class="meta"><a href="@/loveball/privacy/">Privacy</a> · <a href="@/loveball/support/">Support</a></p></div><div class="art loveball-art"><img src="@/assets/loveball/icon.png" alt="LOVE BALL app icon" width="1024" height="1024"></div></article><article class="app-card"><div class="card-copy"><div class="eyebrow">Our apps / 08 · iPhone</div><h2>Pristine Disk</h2><p class="lead">AI-assisted cleanup.<br>Always your decision.</p><p>Review large videos, similar photos and files in selected folders. On-device analysis helps you find clutter while you choose what to keep.</p><div class="app-card-actions"><a class="button" href="@/pristinedisk-ios/">Explore Pristine Disk for iPhone</a> {{APP_STORE:pristinedisk-ios}}</div><p class="meta"><a href="@/pristinedisk-ios/privacy/">Privacy</a> · <a href="@/pristinedisk-ios/support/">Support</a></p></div><div class="art pristine-art"><img src="@/assets/pristinedisk-ios/icon.png" alt="Pristine Disk iPhone app icon" width="1024" height="1024"></div></article><article class="app-card expense-card"><div class="card-copy"><h2>iBudgetProAi</h2><p class="lead">Ask your budget where your money went.</p><p>Get answers about your spending on your iPhone, scan receipts, and manage separate budgets in different currencies.</p><div class="app-card-actions"><a class="button" href="@/ibudgetpro-ai/">Explore iBudgetProAi</a></div></div><div class="art expense-art"><img src="@/assets/ibudgetpro-ai/icon.png" alt="" width="512" height="512" loading="lazy"></div></article></main>''')
page('anywarranty','Any.Warranty — NetanelVision','Keep receipts, purchase details, and warranty dates together with Any.Warranty for iPhone.', '''<main id="main"><section class="intro"><a class="back" href="@/">All apps</a><h1>Keep the receipt.<br>Lose the worry.</h1><p class="lead">Any.Warranty keeps the details of the things you own together, from the day you buy them to the day you need them.</p></section><section class="app-card"><div class="card-copy"><div class="eyebrow">Any.Warranty / iPhone</div><h2>A home for your<br>purchase details.</h2><p>Save receipt photos, serial numbers, notes, and warranty dates. Organize your items and find the information you need without searching through paperwork.</p>{{APP_STORE_ACTION}} <a class="button secondary" href="mailto:netanelvision@gmail.com?subject=Any.Warranty%20support">Contact support</a></div><div class="art"><img src="@/assets/anywarranty.png" alt="Any.Warranty app icon" width="1024" height="1024"></div></section><section class="features" aria-label="Features"><div><span class="feature-number">01 / ORGANIZE</span><h2>Everything together</h2><p>Keep purchase details and receipt images with each item. Categories help you find your way back.</p></div><div><span class="feature-number">02 / REMEMBER</span><h2>Know your dates</h2><p>Track warranty expiration dates and set reminders for the items that matter.</p></div><div><span class="feature-number">03 / KEEP A COPY</span><h2>Your choice of backup</h2><p>Optional Google Drive and Dropbox backup and restore. Features depend on your installed app version.</p></div></section><div class="note"><h2>Your records. Your control.</h2><p>Records are stored on your device. Connect a cloud account when you want to use cloud backup. Google Drive backup uses the app’s private data folder.</p><a href="@/anywarranty/privacy/">Read the privacy policy</a> · <a href="@/anywarranty/terms/">Terms of use</a></div></main>''')
page('anywarranty/privacy','Any.Warranty Privacy Policy — NetanelVision','How Any.Warranty handles your records, photos, Google Drive and Dropbox backups, and support information.', '''<main id="main" class="legal"><section class="intro"><a class="back" href="@/anywarranty/">Any.Warranty</a><h1>Privacy policy</h1><p class="meta">Effective September 22, 2026</p><p>This policy describes how NetanelVision handles information in Any.Warranty and on this website. Contact: <a href="mailto:netanelvision@gmail.com">netanelvision@gmail.com</a>.</p></section><h2>Information you put in the app</h2><p>Any.Warranty stores the records you create, including item names, purchase details, serial numbers, categories, notes, warranty dates, reminders, and receipt or document images. These records are kept in the app’s local storage so you can organize and view your warranties.</p><h2>Device permissions</h2><p>Camera and photo permissions let you scan or attach documents. Notification permission lets the app show reminders. You can change these permissions in iOS Settings. Features that need a permission may be unavailable when it is disabled.</p><h2>Optional cloud backup</h2><p>If you connect Google Drive or Dropbox, the app can upload a copy of its database, including the records and images stored in it, to your selected cloud account and download it when you request a restore. A restore replaces the current app database. Depending on the app version and your settings, iCloud or your device’s backup service may also hold copies of app data.</p><h2>Google account and Google Drive data</h2><p>Google Sign-In provides account information, including your email address, to identify the connected backup account. Authentication credentials allow the app to access that account without asking for your Google password. Any.Warranty uses the Google Drive app-data permission to create, find, update, and download its own backup in a private application folder. This permission does not grant access to your ordinary Drive documents.</p><p>Google data is used to provide the sign-in, backup, and restore features you choose. It is not sold, used for advertising, or used to train AI models. Any.Warranty’s use and transfer of information received from Google APIs follows the <a href="https://developers.google.com/terms/api-services-user-data-policy">Google API Services User Data Policy</a>, including its Limited Use requirements.</p><h2>Sharing and service providers</h2><p>Cloud backups are sent to the provider you connect. Google, Dropbox, and Apple process information under their own policies. NetanelVision does not receive your cloud password. If you contact support, we receive your email address, message, and any attachments you send; we use them to respond and resolve your request. Please avoid sending sensitive receipt details unless needed for support.</p><h2>Website and service requests</h2><p>This website does not include advertising, analytics scripts, or tracking cookies. GitHub Pages hosts the website and may process IP addresses and technical request logs to operate and secure its service. App update-information requests may include the app version, language, and technical connection information. See <a href="https://docs.github.com/en/site-policy/privacy-policies/github-general-privacy-statement">GitHub’s privacy statement</a>.</p><h2>Storage, retention, and deletion</h2><p>Local records remain until you delete them or remove the app’s data. Cloud backups are separate copies and can remain after local records are deleted or the app is uninstalled. Manage or delete those backups through the relevant provider; for Google Drive, use its app-management settings to manage hidden app data. Revoking access or signing out stops future authorized access but does not itself delete existing backups.</p><p>You can revoke Google access in your Google Account’s third-party connections settings and manage Dropbox access in your Dropbox account. Support correspondence is retained as needed to handle the request and related follow-up. Email us to request access, correction, or deletion of information held by NetanelVision. We cannot directly delete records stored only on your device or in your personal cloud account.</p><h2>Protecting your information</h2><p>Access to your device and cloud account helps protect your records. Use a device passcode and protect your cloud credentials. No storage or transmission method can guarantee absolute security.</p><h2>Children and policy changes</h2><p>Any.Warranty is intended for general use and is not directed at children under 13. If you believe a child has sent us personal information, contact us. We may update this policy when the app or our practices change; the effective date above identifies the latest revision.</p><h2>Questions?</h2><p>Email <a href="mailto:netanelvision@gmail.com">netanelvision@gmail.com</a> for privacy questions or requests.</p></main>''')
page('anywarranty/terms','Any.Warranty Terms of Use — NetanelVision','Terms for using Any.Warranty and its optional backup services.', '''<main id="main" class="legal"><section class="intro"><a class="back" href="@/anywarranty/">Any.Warranty</a><h1>Terms of use</h1><p class="meta">Effective September 22, 2026</p><p>These terms apply to Any.Warranty, provided by NetanelVision. By using the app, you agree to these terms.</p></section><h2>Using the app</h2><p>Any.Warranty helps you organize purchase and warranty information. You are responsible for the records you add and for using the app lawfully. Store only information you have permission to use.</p><h2>Warranty information and reminders</h2><p>The app does not issue, extend, or guarantee a product warranty. Verify coverage and deadlines with the seller or manufacturer. Reminder delivery depends on your device and notification settings; keep independent records of important deadlines.</p><h2>Backups and third-party services</h2><p>Cloud services require your own account and are subject to the provider’s terms, availability, permissions, and storage limits. Keep an independent copy of important documents. Restoring a backup replaces local app records, and uploading a new backup may replace a previous copy.</p><h2>Availability</h2><p>Features may change or be unavailable temporarily. To the extent permitted by applicable law, the app is provided as available without guarantees of uninterrupted operation or error-free data recovery. These terms do not limit rights or remedies that cannot be excluded under applicable consumer law.</p><h2>Privacy and contact</h2><p>Read our <a href="@/anywarranty/privacy/">privacy policy</a> for details about information handling. Questions about the app or these terms can be sent to <a href="mailto:netanelvision@gmail.com">netanelvision@gmail.com</a>.</p></main>''')
page('404','Page not found — NetanelVision','This page could not be found.','<main id="main"><section class="intro"><div class="eyebrow">404</div><h1>Nothing here yet.</h1><p>Find your app on the NetanelVision homepage.</p><a class="button" href="@/">Explore our apps</a></section></main>')
# GitHub serves 404.html at arbitrary depths; use the known project base for its links.
(root/'404.html').write_text((root/'404/index.html').read_text().replace('../','/appswebsite/'))
(root/'404/index.html').unlink();(root/'404').rmdir()
(root/'.nojekyll').touch()

page(
    'ibudgetpro',
    'iBudgetPro — Household Budget & Expense Tracker | NetanelVision',
    'Track income, expenses, and savings. Organize receipts, set spending limits, and manage your household budget.',
    (Path(__file__).parent / 'pages' / 'expense-manager.html').read_text(),
)
page(
    'ibudgetpro/he',
    'iBudgetPro — ניהול תקציב והוצאות | NetanelVision',
    'עקבו אחרי הכנסות, הוצאות וחסכונות, ארגנו קבלות וקבעו תקרות הוצאה לתקציב המשפחתי.',
    (Path(__file__).parent / 'pages' / 'expense-manager-he.html').read_text(),
    lang='he',
)

page("ibudgetpro/privacy", "iBudgetPro — מדיניות פרטיות", "מדיניות הפרטיות של iBudgetPro וכלכלת הבית: נתונים, קבלות, הרשאות וגיבויים.", '<main id="main" class="legal" lang="he" dir="rtl"><section class="intro"><a class="back" href="@/ibudgetpro/">iBudgetPro — כלכלת הבית</a><h1>מדיניות פרטיות</h1><p class="meta">עודכן: 27 בספטמבר 2026</p><p>מדיניות זו מתארת את הטיפול במידע באפליקציית iBudgetPro (כלכלת הבית / iBudgetProil) של NetanelVision. לפניות: <a href="mailto:netanelvision@gmail.com">netanelvision@gmail.com</a>.</p></section><h2>המידע שאתם שומרים</h2><p>האפליקציה שומרת במכשיר את הנתונים שאתם מזינים: תקציבים, הכנסות והוצאות, קטגוריות, תאריכים, סכומים, סוגי תשלום, הערות, חסכונות ועדכוני שווי, תמונות קבלות, מסמכי PDF ופרטי קבלות. הנתונים משמשים להצגת הרשומות, לחיפוש, לחישובים, לגרפים ולדוחות.</p><h2>מצלמה, תמונות ומסמכים</h2><p>גישה למצלמה ולתמונות מאפשרת לצלם ולצרף קבלות. בחירת מסמך מאפשרת לשמור עותק שלו באפליקציה. זיהוי פרטים מתמונות נעשה במכשיר באמצעות מנגנון הזיהוי של Apple; יש לבדוק את התוצאה לפני שמירה. מסמכי PDF נשמרים לצפייה ולשיתוף, ללא זיהוי טקסט.</p><h2>מיקום וכתובת קבלה</h2><p>אם אישרתם גישה למיקום, האפליקציה יכולה להשתמש במיקום בעת צילום קבלה כדי למלא כתובת. המרת המיקום לכתובת עשויה להשתמש בשירותי Apple. אפשר להזין כתובת ידנית ולשנות את הרשאת המיקום בהגדרות iOS.</p><h2>תזכורות ואבטחת גישה</h2><p>הרשאת התראות מאפשרת להציג תזכורות מקומיות. נעילה באמצעות Face ID או Touch ID מטופלת במנגנון האימות של מערכת ההפעלה; האפליקציה אינה מקבלת את נתוני הפנים או טביעת האצבע שלכם. ניתן לנהל הרשאות בהגדרות המכשיר.</p><h2>גיבוי, שחזור ושיתוף</h2><p>אם תבחרו בגיבוי לענן, עותק מנתוני האפליקציה והקבצים המצורפים עשוי להישמר בחשבון iCloud או Dropbox שלכם. השירותים כפופים למדיניות של Apple ושל Dropbox. גיבוי באימייל או שיתוף מסמך מעבירים את המידע שבחרתם לאפליקציה או לנמען שבחרתם. שחזור עשוי להחליף נתונים קיימים; שמרו עותק של מידע חשוב.</p><h2>המרת מטבע וחיבור לרשת</h2><p>בקשות לשערי חליפין נשלחות לשירות Frankfurter וכוללות את קודי המטבעות המבוקשים. חישוב הסכום המומר נעשה באפליקציה. שירותים מקוונים עשויים לעבד כתובת IP ופרטים טכניים הנדרשים לתקשורת. גיבויים ושירותי רשת כפופים גם לתנאי ספקיהם.</p><h2>שמירה ומחיקה</h2><p>אפשר למחוק רשומות באפליקציה. הסרת האפליקציה מסירה בדרך כלל את הנתונים המקומיים שלה, אך אינה מוחקת עותקים בגיבויי ענן, באימייל או אצל נמעני שיתוף. יש לנהל ולמחוק עותקים אלה בשירות שבו נשמרו. ניתוק חשבון ענן אינו מוחק בהכרח גיבויים קיימים.</p><h2>פנייה לתמיכה והאתר</h2><p>כאשר אתם פונים לתמיכה, אנו מקבלים את כתובת האימייל, ההודעה והקבצים שאתם שולחים, ומשתמשים בהם לטיפול בפנייה. הימנעו מצירוף מידע רגיש שאינו נחוץ. האתר מאוחסן ב־GitHub Pages, שעשוי לעבד כתובות IP ויומני בקשות לצורך תפעול ואבטחה.</p><h2>שאלות ועדכונים</h2><p>לשאלות או לבקשות בנוגע למידע ששלחתם אלינו, כתבו ל־<a href="mailto:netanelvision@gmail.com">netanelvision@gmail.com</a>. אין לנו אפשרות למחוק מרחוק מידע שנמצא רק במכשיר או בחשבון הענן האישי שלכם. המדיניות עשויה להתעדכן בהתאם לשינויים באפליקציה; תאריך העדכון מופיע למעלה.</p></main>')


# GitHub Pages serves static files. Keep old bookmarks working on either host.
for suffix, lang in (('', 'en'), ('/he', 'he'), ('/privacy', 'he')):
    old_route = 'expense-manager' + suffix
    target = '../' * len(old_route.split('/')) + 'ibudgetpro' + suffix + '/'
    canonical = 'https://apps.treasure-tales.com/ibudgetpro' + suffix + '/'
    label = 'המשך ל־iBudgetPro' if lang == 'he' else 'Continue to iBudgetPro'
    out = root / old_route
    out.mkdir(parents=True, exist_ok=True)
    (out / 'index.html').write_text(
        f'<!doctype html><html lang="{lang}"><head><meta charset="utf-8">'
        f'<meta http-equiv="refresh" content="0;url={target}">'
        f'<link rel="canonical" href="{canonical}"><title>iBudgetPro</title>'
        f'</head><body><a href="{target}">{label}</a></body></html>'
    )

# Sifrilo content is kept in readable HTML templates.
for route,filename,title,description in [
    ('sifrilo/he','sifrilo.html','Sifrilo — חשבון, כתיב ואותיות | NetanelVision','תרגול חשבון, כתיב ואותיות בעברית ובאנגלית, עם פרסים, תעודות והגדרות להורים.'),
    ('sifrilo/he/privacy','sifrilo-privacy.html','Sifrilo — מדיניות פרטיות | Privacy Policy','איך Sifrilo מטפלת בנתוני תרגול, תמונות, הקלטות, דוחות ומנויים.'),
    ('sifrilo/he/support','sifrilo-support.html','Sifrilo — תמיכה ועזרה | Support','תמיכה ב־Sifrilo: הגדרות תרגול, הקלטות, דוחות להורים, רכישות ויצירת קשר.')
]:
    content=(Path(__file__).parent/'pages'/filename).read_text()
    page(route,title,description,content,lang='he')

# Full English pages for App Store localization.
for route,filename,title,description in [
    ('sifrilo','sifrilo-en.html','Sifrilo — Math, Spelling and Letters | NetanelVision','Math, spelling and letter practice in Hebrew and English for children ages 4 and up.'),
    ('sifrilo/privacy','sifrilo-privacy-en.html','Sifrilo — Privacy Policy','How Sifrilo handles practice data, images, recordings, reports and subscriptions.'),
    ('sifrilo/support','sifrilo-support-en.html','Sifrilo — Support','Help with Sifrilo practice settings, recordings, parent reports and purchases.')
]:
    content=(Path(__file__).parent/'pages'/filename).read_text()
    page(route,title,description,content,lang='en')

# Preserve previously shared English URLs as aliases to the default language.
for suffix in ('', 'privacy/', 'support/'):
    target='../' if not suffix else '../../'+suffix
    out=root/'sifrilo/en'/suffix
    out.mkdir(parents=True,exist_ok=True)
    (out/'index.html').write_text(f'<!doctype html><html lang="en"><head><meta charset="utf-8"><meta http-equiv="refresh" content="0;url={target}"><title>Sifrilo — Page moved</title></head><body><a href="{target}">Continue to Sifrilo</a></body></html>')

# BabySafeDrive+ pages match the existing static site and use the app's real icon.
for suffix, title, description in [
    ('', 'BabySafeDrive+ — NetanelVision', 'Driving and scheduled reminders to help parents remember to check their child before leaving the car.'),
    ('support', 'BabySafeDrive+ — Support', 'Help with BabySafeDrive+ reminders, location permissions, driving detection and support.'),
    ('privacy', 'BabySafeDrive+ — Privacy Policy', 'How BabySafeDrive+ handles location, reminders, driving history and support diagnostics.')
]:
    filename='babysafedrive'+('-'+suffix if suffix else '')+'.html'
    content=(Path(__file__).parent/'pages'/filename).read_text()
    page('babysafedrive'+('/'+suffix if suffix else ''), title, description, content)

# Pristine Disk macOS product, support and privacy pages.
for suffix, title, description in [
    ('', 'Pristine Disk — Mac Cleanup for Developers | NetanelVision', 'Find storage clutter and review build output, debug files, project dependencies, caches, duplicates and Downloads on your Mac.'),
    ('support', 'Pristine Disk — Support', 'Help with folder permissions, free scans, Pro subscriptions, cleanup and scheduled checks.'),
    ('privacy', 'Pristine Disk — Privacy Policy', 'How Pristine Disk handles local file scans, folder permissions, subscriptions and support messages.')
]:
    filename='pristinedisk'+('-'+suffix if suffix else '')+'.html'
    page('pristinedisk'+('/'+suffix if suffix else ''), title, description, (Path(__file__).parent/'pages'/filename).read_text())

# LOVE BALL product, support and privacy pages.
for suffix, title, description in [
    ('', 'LOVE BALL — Discover Your Cosmic Spark | NetanelVision', 'A romantic, mystical numerology experience for iPhone and iPad. Two birth dates, a crystal ball, and a playful compatibility reading.'),
    ('support', 'LOVE BALL — Support', 'Help with LOVE BALL readings, sound effects, keyboard controls and sharing.'),
    ('privacy', 'LOVE BALL — Privacy Policy', 'How LOVE BALL handles birth dates, optional names, local preferences and sharing.')
]:
    filename='loveball'+('-'+suffix if suffix else '')+'.html'
    page('loveball'+('/'+suffix if suffix else ''), title, description, (Path(__file__).parent/'pages'/filename).read_text())

# Pristine Disk iPhone pages are separate from the Mac product.
for suffix, title, description in [
    ('', 'Pristine Disk: AI Smart Cleaner for iPhone | NetanelVision', 'On-device photo, video and selected-folder file cleanup. Preview and confirm every deletion.'),
    ('support', 'Pristine Disk for iPhone — Support', 'Help with photo permissions, file scanning, AI review, cached analysis and deletion.'),
    ('privacy', 'Pristine Disk for iPhone — Privacy Policy', 'How Pristine Disk for iPhone handles photos, selected files, on-device AI, cached analysis and support.')
]:
    filename='pristinedisk-ios'+('-'+suffix if suffix else '')+'.html'
    page('pristinedisk-ios'+('/'+suffix if suffix else ''), title, description, (Path(__file__).parent/'pages'/filename).read_text())

# TreasureTales: English default, Hebrew under /treasuretales/he/.
for route, filename, title, description, lang in [
    ('treasuretales', 'treasuretales.html', 'TreasureTales — Every Place Hides a Story | NetanelVision', 'An interactive treasure hunt combining maps, puzzles and augmented reality characters for families and friends.', 'en'),
    ('treasuretales/support', 'treasuretales-support.html', 'TreasureTales — Support', 'Help with TreasureTales location, AR characters, safety and account deletion.', 'en'),
    ('treasuretales/privacy', 'treasuretales-privacy.html', 'TreasureTales — Privacy Policy', 'How TreasureTales handles account information, location, camera, adventure progress and account deletion.', 'en'),
    ('treasuretales/he', 'treasuretales-he.html', 'TreasureTales — כל מקום מסתיר סיפור | NetanelVision', 'ציד אוצרות אינטראקטיבי שמשלב מפה, חידות ודמויות במציאות רבודה.', 'he'),
    ('treasuretales/he/support', 'treasuretales-he-support.html', 'TreasureTales — תמיכה', 'תמיכה ב־TreasureTales: מיקום, דמויות ב־AR, בטיחות ומחיקת חשבון.', 'he'),
    ('treasuretales/he/privacy', 'treasuretales-he-privacy.html', 'TreasureTales — מדיניות פרטיות', 'מדיניות הפרטיות של TreasureTales: חשבון, מיקום, מצלמה, התקדמות ומחיקת חשבון.', 'he'),
]:
    page(route, title, description, (Path(__file__).parent/'pages'/filename).read_text(), lang=lang)


for route, filename, title, description in [
    ('ibudgetpro-ai', 'ibudgetpro-ai.html', 'iBudgetProAi — AI Budget Advisor | NetanelVision', 'Ask about your spending, scan receipts, and manage multiple budgets with iBudgetProAi for iPhone.'),
    ('ibudgetpro-ai/privacy', 'ibudgetpro-ai-privacy.html', 'iBudgetProAi — Privacy Policy', 'How iBudgetProAi handles budget data, on-device AI conversations, receipts, and backups.'),
    ('ibudgetpro-ai/support', 'ibudgetpro-ai-support.html', 'iBudgetProAi — Support', 'Get help with the Budget Advisor, receipt scanning, and iBudgetProAi backups.'),
]:
    page(route, title, description, (Path(__file__).parent / 'pages' / filename).read_text())
