"""Script bank: python studio/bank.py -> writes studio/scripts/sNN.json (one per day).
Each script makes a ~60 s video and a ~15 s reel (hook + reel_pick beats + CTA).
Templates: hook big three slam undo brand zip history restore restore_keep counter notifs toggle schedule
chips pricing badges checklist count25 timeline export hours upload stores usecases question terminal cta
"""
import json, os

STY = [("anton", ("trap", 140), "dark"), ("mont", ("lofi", 84), "night"), ("archivo", ("house", 126), "bold"),
       ("poppins", ("pop", 112), "fresh"), ("fira", ("synthwave", 100), "tech")]
TAGS = {
    "a": "#shopify #shopifyapp #shopifystore #ecommerce #storebackup",
    "b": "#shopify #shopifyapp #shopifytips #ecommerce #storebackup",
    "c": "#shopify #shopifyapp #ecommercetips #smallbusiness #storebackup",
    "d": "#shopify #shopifyapp #shopifydeveloper #ecommerce #storebackup",
}
END = "Sbit: Store Backup & Restore, free on the Shopify App Store 👉 link in bio"

S = []


def add(beats, pick, cap_v, cap_r, tags="a"):
    S.append({"beats": beats, "reel_pick": pick,
              "caption_video": f"{cap_v}\n\n{END}\n\n{TAGS[tags]}",
              "caption_reel": f"{cap_r}\n\nLink in bio 👆\n\n{TAGS[tags]}"})


# 1 Theme update broke the store
add([
    ["hook", "You updated your theme. Now your homepage is broken.", {"lines": ["THEME UPDATE", "BROKE MY", "HOMEPAGE"], "accent": 2, "emoji": "🫠", "glitch": True}],
    ["big", "Sections gone. Settings reset. Customers are already landing on it.", {"lines": ["SECTIONS GONE.", "SETTINGS RESET."], "accent": 1, "emoji": "😵", "shake": True}],
    ["undo", "And there's no undo button for that.", {}],
    ["brand", "Unless you have Sbit.", {"tag": "Back up everything. Restore anytime."}],
    ["zip", "Sbit backs up your themes along with twenty-four other types of store data.", {}],
    ["history", "Open yesterday's backup, from before the update.", {}],
    ["restore", "Pick only what you need, and restore it.", {"click": True}],
    ["restore_keep", "Everything else in your store stays exactly as it is.", {}],
    ["three", "Theme back. Sales back. Stress gone.", {"items": ["THEME BACK.", "SALES BACK.", "STRESS GONE."]}],
    ["notifs", "Turn on automatic backups, and you always have yesterday's version ready.", {}],
    ["big", "Next time, update without the fear.", {"lines": ["UPDATE", "WITHOUT FEAR."], "accent": 1, "emoji": "😎"}],
    ["cta", "Get Sbit free on the Shopify App Store. Link in bio.", {"head": "BACK UP FIRST."}],
], [1, 5], "Updated your theme and broke your homepage? 🫠\n\nSbit backs up your themes with 24 other data types, so you can bring back yesterday's version in a few clicks.",
    "Theme update broke your store? Bring back yesterday's version 🫠", "b")

# 2 Uninstalled app wiped metafields
add([
    ["hook", "You uninstalled one app, and your product data disappeared with it.", {"lines": ["Uninstalled", "one app…"], "italic": "and the data went too", "emoji": "😶", "night": True}],
    ["big", "Size charts, custom fields, product specs. All stored in metafields.", {"lines": ["Your metafields", "were in there."], "accent": 1, "emoji": "📦"}],
    ["question", "Most backup apps don't even save metafields.", {}],
    ["brand", "Sbit does.", {"tag": "Metafields and metaobjects included."}],
    ["chips", "Products, metafields, metaobjects, files, pages. Pick what to save, or save everything.", {"items": ["Products", "Metafields", "Metaobjects", "Files", "Pages", "Collections"]}],
    ["zip", "All twenty-five data types go into one secure ZIP.", {}],
    ["history", "When something goes missing, open a backup from before.", {}],
    ["restore", "Tick metafields, and restore.", {"click": True}],
    ["big", "Your custom data is back where it belongs.", {"lines": ["Custom data", "back."], "accent": 1, "emoji": "✅"}],
    ["toggle", "Turn on automatic backups once, and stop worrying.", {}],
    ["cta", "Protect every field. Get Sbit free on the Shopify App Store.", {"head": "Back it all up."}],
], [2, 4], "Uninstalled an app and lost your metafields? 😶\n\nMost backup apps skip metafields and metaobjects. Sbit backs them up, with 23 more data types.",
    "Most backup apps don't save metafields. Sbit does 📦", "d")

# 3 Black Friday prep
add([
    ["hook", "Before your biggest sale of the year, do this one thing.", {"lines": ["BEFORE YOUR", "BIG SALE", "DO THIS"], "accent": 2, "emoji": "🛍️"}],
    ["big", "Sale week means bulk price edits, new collections, theme tweaks.", {"lines": ["BULK EDITS.", "NEW THEMES."], "accent": 1, "emoji": "⚡"}],
    ["big", "One wrong edit can wipe out your best sellers in seconds.", {"lines": ["ONE WRONG EDIT", "= LOST SALES"], "accent": 1, "emoji": "💸", "shake": True}],
    ["brand", "So back up first, with Sbit.", {"tag": "Back up everything. Restore anytime."}],
    ["export", "One click exports your whole store.", {}],
    ["count25", "Twenty-five types of data, from products to themes to redirects.", {}],
    ["notifs", "Then switch on daily backups for the whole sale week.", {}],
    ["history", "If an edit goes wrong, open the backup from that morning.", {}],
    ["restore", "Restore just the prices or products you broke.", {"click": True, "fast": True}],
    ["three", "Sell more. Stress less. Lose nothing.", {"items": ["SELL MORE.", "STRESS LESS.", "LOSE NOTHING."]}],
    ["cta", "Prep your store today. Sbit is free on the Shopify App Store.", {"head": "BACK UP FIRST."}],
], [2, 4], "Big sale coming? Back up before you bulk edit 🛍️\n\nOne wrong edit can wipe out your best sellers. Sbit exports your whole store in one click and restores only what broke.",
    "Before your biggest sale, back up your store 🛍️", "c")

# 4 Bulk price edit gone wrong
add([
    ["hook", "Someone bulk-edited your prices. Everything is now one rupee.", {"lines": ["Every price", "is now ₹1"], "italic": "and orders are coming in", "emoji": "😱"}],
    ["big", "A typo in a bulk edit can change hundreds of products at once.", {"lines": ["One typo.", "Hundreds of products."], "accent": 1, "emoji": "⌨️"}],
    ["undo", "Shopify can't undo it for you.", {}],
    ["brand", "Sbit can.", {"tag": "Restore products in a few clicks."}],
    ["history", "Open the backup from before the edit.", {}],
    ["restore", "Tick products, leave orders unticked.", {"click": False}],
    ["restore_keep", "So the orders you already got stay safe.", {}],
    ["restore", "Then restore.", {"click": True, "fast": True}],
    ["counter", "Every price, back to what it was.", {"target": 300, "label": "prices fixed"}],
    ["notifs", "With automatic backups, there's always a recent copy.", {}],
    ["cta", "Get Sbit free on the Shopify App Store. Link in bio.", {"head": "Fix it fast."}],
], [2, 8], "Bulk edit gone wrong? 😱\n\nShopify can't undo it. Sbit restores your products from a backup, and the orders you already got stay safe.",
    "Wrong bulk price edit? Restore every price from a backup 😱", "b")

# 5 Shopify won't undo your mistakes
add([
    ["hook", "Does Shopify back up your products for you?", {"lines": ["Does Shopify", "back up your", "products?"], "accent": 2, "emoji": "🤔"}],
    ["big", "Shopify keeps the platform running. Your own mistakes are on you.", {"lines": ["Your mistakes", "are on you."], "accent": 1, "emoji": "😬"}],
    ["three", "A bad import. A deleted collection. A broken theme.", {"items": ["Bad import.", "Deleted collection.", "Broken theme."]}],
    ["undo", "None of these come with an undo button.", {}],
    ["brand", "That's why store owners use Sbit.", {"tag": "Your store's safety net."}],
    ["zip", "It saves twenty-five types of store data into one secure ZIP.", {}],
    ["schedule", "On a schedule you choose. Daily, weekly or monthly.", {}],
    ["history", "Every backup sits in your history.", {}],
    ["restore", "And you restore only what you need.", {"click": True}],
    ["pricing", "Start on the free plan. Upgrade when you grow.", {}],
    ["cta", "Add your safety net. Sbit, free on the Shopify App Store.", {"head": "Get a safety net."}],
], [2, 3], "Shopify can't undo your own mistakes 🤔\n\nA bad import, a deleted collection, a broken theme. Sbit keeps backups of 25 data types so you can restore what you need.",
    "Shopify can't undo your mistakes. Sbit can 🤔", "c")

# 6 Expanding to a new market
add([
    ["hook", "Launching a store for a new country?", {"lines": ["LAUNCHING IN", "A NEW", "COUNTRY?"], "accent": 2, "emoji": "🌍"}],
    ["hours", "Copying products, pages and menus by hand can take days.", {}],
    ["brand", "Sbit copies it for you.", {"tag": "Copy your store in minutes."}],
    ["export", "Export your main store in one click.", {}],
    ["upload", "Upload the ZIP to your new store.", {}],
    ["restore", "Pick what to bring over: products, collections, pages.", {"click": True}],
    ["stores", "And your new store is ready in minutes.", {}],
    ["usecases", "Perfect for new markets, wholesale, or a fresh rebrand.", {}],
    ["three", "No copy-paste. No CSV. No developer.", {"items": ["NO COPY-PASTE.", "NO CSV.", "NO DEVELOPER."]}],
    ["cta", "Go global faster. Sbit, free on the Shopify App Store.", {"head": "GO GLOBAL."}],
], [3, 4], "Launching a store for a new country? 🌍\n\nExport your main store, upload the ZIP to the new one, and pick what to bring over. Ready in minutes, no CSV mess.",
    "New country, new store. Copy everything in minutes 🌍", "a")

# 7 Three mistakes
add([
    ["hook", "Three backup mistakes Shopify owners make.", {"lines": ["3 backup", "mistakes"], "italic": "you're probably making", "emoji": "🚩"}],
    ["big", "Mistake one. Only backing up products.", {"lines": ["#1", "Only products."], "accent": 1, "emoji": "📦"}],
    ["checklist", "Your store also has customers, metafields, themes, files and more.", {}],
    ["big", "Mistake two. Backing up by hand, when you remember.", {"lines": ["#2", "Only when you remember."], "accent": 1, "emoji": "🧠"}],
    ["toggle", "Automatic backups fix that. Turn them on once.", {}],
    ["big", "Mistake three. Having no easy way to restore.", {"lines": ["#3", "No easy restore."], "accent": 1, "emoji": "🧩"}],
    ["restore", "With Sbit, you pick a backup, tick what you need, and restore.", {"click": True}],
    ["brand", "Sbit fixes all three.", {"tag": "25 data types. Auto backups. Easy restore."}],
    ["count25", "Twenty-five data types, backed up automatically.", {}],
    ["cta", "Stop making these mistakes. Get Sbit free. Link in bio.", {"head": "Fix all three."}],
], [1, 3], "3 backup mistakes Shopify owners make 🚩\n\n1. Only backing up products\n2. Backing up only when you remember\n3. No easy way to restore\n\nSbit fixes all three.",
    "Backup mistake #1: only saving your products 🚩", "c")

# 8 Freelancer / agency
add([
    ["hook", "Freelancers, back up your client's store before you touch it.", {"lines": ["FREELANCERS", "READ THIS", "FIRST"], "accent": 2, "emoji": "💻"}],
    ["big", "One wrong script on a client store, and it's your reputation on the line.", {"lines": ["THEIR STORE.", "YOUR REPUTATION."], "accent": 1, "emoji": "😰"}],
    ["brand", "Sbit is your undo button.", {"tag": "Back up before every change."}],
    ["export", "Take a full backup before you start.", {}],
    ["terminal", "Twenty-five data types, encrypted, in one ZIP.", {"upto": 4}],
    ["history", "If something breaks, you have the before version.", {}],
    ["restore", "Restore only what you touched.", {"click": True}],
    ["restore_keep", "And the client's live orders stay safe.", {}],
    ["three", "Work faster. Break nothing. Keep clients.", {"items": ["WORK FASTER.", "BREAK NOTHING.", "KEEP CLIENTS."]}],
    ["cta", "Add Sbit to every client store. It's free to start.", {"head": "BACK UP FIRST."}],
], [1, 3], "Freelancers and agencies: back up before you touch a client's store 💻\n\nSbit gives you a full before-version of 25 data types, and you restore only what you changed.",
    "Freelancers: back up before you touch a client store 💻", "d")

# 9 Test a new design on a copy
add([
    ["hook", "Want to redesign your store without risking live sales?", {"lines": ["Redesign", "without risk?"], "emoji": "🎨"}],
    ["big", "Test it on a copy of your store first.", {"lines": ["Test on", "a copy first."], "accent": 1, "emoji": "🧪"}],
    ["brand", "Sbit makes the copy.", {"tag": "Copy your store in minutes."}],
    ["export", "Export your live store in one click.", {}],
    ["upload", "Upload it to a development store.", {}],
    ["stores", "Now you have a real copy, with real products, to play with.", {}],
    ["big", "Break things. Try ideas. Your live store doesn't notice.", {"lines": ["Break things.", "Live store is fine."], "accent": 1, "emoji": "😌"}],
    ["notifs", "And your live store keeps backing itself up, every night.", {}],
    ["cta", "Redesign with confidence. Get Sbit free. Link in bio.", {"head": "Test safely."}],
], [1, 3], "Redesign your store without risking live sales 🎨\n\nExport your live store with Sbit, upload it to a development store, and test on a real copy.",
    "Test your redesign on a copy of your store first 🧪", "d")

# 10 Full order history
add([
    ["hook", "Your accountant wants every order since day one.", {"lines": ["EVERY ORDER", "SINCE", "DAY ONE?"], "accent": 2, "emoji": "🧾"}],
    ["timeline", "Many backup tools only reach the last sixty days of orders. Sbit backs up your full order history.", {}],
    ["brand", "Sbit backs up all of it.", {"tag": "Full order history included."}],
    ["chips", "Orders, customers, products, and more, in one place.", {"items": ["Orders", "Customers", "Products", "Collections", "Pages", "Files"]}],
    ["export", "Export it all in one click.", {}],
    ["zip", "Everything lands in one secure ZIP you can download.", {}],
    ["schedule", "Set it to run every month, so records are always current.", {}],
    ["three", "Tax season? Audit? Store sale? Ready.", {"items": ["TAX SEASON?", "AUDIT?", "READY."]}],
    ["cta", "Keep every order safe. Sbit, free on the Shopify App Store.", {"head": "KEEP EVERY ORDER."}],
], [1, 4], "Need every order since day one? 🧾\n\nSbit backs up your full order history, not just recent orders, along with customers, products and more.",
    "Every order since day one, backed up 🧾", "c")

# 11 Night routine
add([
    ["hook", "What happens to your store at two in the morning?", {"lines": ["What happens", "at 2 AM?"], "emoji": "🌙", "night": True}],
    ["big", "If you use Sbit, it quietly backs itself up.", {"lines": ["It backs", "itself up."], "accent": 1, "emoji": "💤"}],
    ["toggle", "You turn on automatic backups once.", {}],
    ["schedule", "Pick daily, weekly or monthly, and the time.", {}],
    ["notifs", "Then every night, a fresh copy is saved.", {}],
    ["zip", "Every copy holds all twenty-five types of store data.", {}],
    ["history", "Wake up, and the backup is already in your history.", {}],
    ["badges", "Encrypted, and only your store can access it.", {"items": ["AES-256 encrypted", "Only your store"]}],
    ["pricing", "Monthly backups are free. Daily backups come with Pro.", {}],
    ["cta", "Let your store back itself up. Get Sbit free.", {"head": "Sleep easy."}],
], [2, 4], "What happens to your store at 2 AM? 🌙\n\nWith Sbit, it quietly backs itself up. Set the schedule once, and wake up to a fresh backup.",
    "At 2 AM your store backs itself up 🌙", "a")

# 12 Metaobjects / custom content
add([
    ["hook", "Built custom content with metaobjects? Is it backed up?", {"lines": ["METAOBJECTS", "BACKED UP?"], "accent": 1, "emoji": "🧩"}],
    ["big", "FAQs, size guides, lookbooks. Hours of work, stored as metaobjects.", {"lines": ["HOURS OF WORK", "IN METAOBJECTS"], "accent": 1, "emoji": "⏳"}],
    ["question", "Most backup apps skip them completely.", {}],
    ["brand", "Sbit backs them up.", {"tag": "Metaobjects and metafields included."}],
    ["slam", "Metaobjects. Metafields. Files. Pages. Menus. Redirects.", {"words": ["METAOBJECTS", "METAFIELDS", "FILES", "PAGES", "MENUS", "REDIRECTS"], "start": 6}],
    ["count25", "Twenty-five data types in total.", {}],
    ["restore", "Lose an entry? Restore it from any backup.", {"click": True}],
    ["three", "Build more. Worry less. Lose nothing.", {"items": ["BUILD MORE.", "WORRY LESS.", "LOSE NOTHING."]}],
    ["cta", "Protect your custom content. Sbit, free on the Shopify App Store.", {"head": "PROTECT IT."}],
], [2, 4], "Built custom content with metaobjects? Back it up 🧩\n\nFAQs, size guides, lookbooks: Sbit backs up metaobjects and metafields, plus 23 more data types.",
    "Metaobjects backed up? Most apps skip them 🧩", "d")

# 13 Cleaning old products
add([
    ["hook", "About to delete old products? Back them up first.", {"lines": ["Deleting old", "products?"], "emoji": "🗑️"}],
    ["big", "Today they're old stock. Next season, you might want them back.", {"lines": ["Old stock today.", "Best seller later?"], "accent": 1, "emoji": "🔄"}],
    ["brand", "Sbit keeps a copy.", {"tag": "Delete with a safety net."}],
    ["export", "Export your store in one click before the clean-up.", {}],
    ["history", "The backup stays in your history.", {}],
    ["restore", "Want a product back? Tick products and restore.", {"click": True}],
    ["counter", "Bring back one, or hundreds.", {"target": 120, "label": "products back"}],
    ["three", "Clean up. Stay safe. Bring it back anytime.", {"items": ["Clean up.", "Stay safe.", "Undo anytime."]}],
    ["cta", "Clean up with a safety net. Get Sbit free.", {"head": "Back up first."}],
], [1, 5], "About to delete old products? Back them up first 🗑️\n\nSbit keeps a copy, so you can bring products back next season with a few clicks.",
    "Delete old products with a safety net 🗑️", "b")

# 14 Wholesale store clone
add([
    ["hook", "Opening a wholesale store next to your retail one?", {"lines": ["RETAIL +", "WHOLESALE?"], "accent": 1, "emoji": "📦"}],
    ["big", "Same products, different store. Don't rebuild it.", {"lines": ["SAME PRODUCTS.", "DON'T REBUILD."], "accent": 1, "emoji": "🙅"}],
    ["brand", "Clone it with Sbit.", {"tag": "Copy your store in minutes."}],
    ["export", "Export your retail store.", {}],
    ["upload", "Upload the ZIP to your wholesale store.", {}],
    ["chips", "Choose what to copy. Products, collections, pages, menus.", {"items": ["Products", "Collections", "Pages", "Menus", "Files", "Metafields"]}],
    ["stores", "Set up in minutes, not days.", {}],
    ["three", "Then just change your prices and go.", {"items": ["COPY.", "ADJUST PRICES.", "LAUNCH."]}],
    ["cta", "Launch wholesale faster. Sbit, free on the Shopify App Store.", {"head": "LAUNCH FASTER."}],
], [3, 4], "Opening a wholesale store next to your retail one? 📦\n\nExport your retail store, upload the ZIP, choose what to copy, then just adjust prices.",
    "Clone your retail store into a wholesale store 📦", "a")

# 15 Security deep dive
add([
    ["hook", "Would you hand your store data to an app you don't trust?", {"lines": ["Who can see", "your store", "data?"], "accent": 2, "emoji": "🔐"}],
    ["question", "Most apps never tell you.", {}],
    ["brand", "Sbit shows you, step by step.", {"tag": "Security, step by step."}],
    ["terminal", "Your backup is packed,", {"upto": 1}],
    ["terminal", "encrypted with A E S two fifty-six,", {"upto": 2, "hi": "AES-256"}],
    ["terminal", "and uploaded over HTTPS.", {"upto": 3, "hi": "HTTPS"}],
    ["badges", "Only your store can access it. And you can delete it anytime.", {"items": ["Only your store", "Delete anytime"]}],
    ["big", "Your data stays your business.", {"lines": ["Your data.", "Your business."], "accent": 1, "emoji": "💼"}],
    ["cta", "Back up safely. Sbit, free on the Shopify App Store.", {"head": "Protected."}],
], [4, 6], "Who can see your store data? 🔐\n\nSbit encrypts every backup with AES-256, uploads over HTTPS, and only your store can access it. Delete anytime.",
    "AES-256 encrypted backups, only your store can open them 🔐", "c")

# 16 Free vs Pro
add([
    ["hook", "Is a backup app worth paying for? Start free and see.", {"lines": ["Free or Pro?"], "emoji": "💰"}],
    ["pricing", "Sbit's free plan gives you a gigabyte of storage and monthly automatic backups.", {}],
    ["count25", "And every backup still covers all twenty-five data types.", {}],
    ["big", "Pro is for busy stores. Daily backups and unlimited storage.", {"lines": ["Pro = daily", "+ unlimited"], "accent": 1, "emoji": "🚀"}],
    ["notifs", "A fresh backup every single day.", {}],
    ["stores", "Pro also lets you copy your store to another store.", {}],
    ["three", "Small store? Free. Growing fast? Pro.", {"items": ["Small? Free.", "Growing? Pro.", "Both: safe."]}],
    ["brand", "Either way, your store is protected.", {"tag": "Start free today."}],
    ["cta", "Try Sbit free on the Shopify App Store. Link in bio.", {"head": "Start free."}],
], [1, 3], "Free or Pro? 💰\n\nFree: 1 GB storage, monthly auto backups, all 25 data types.\nPro ($14.99/mo): daily backups, unlimited storage, copy to another store.",
    "Start free: monthly auto backups of all 25 data types 💰", "c")

# 17 Restore just one collection
add([
    ["hook", "Deleted one collection? You don't need to restore your whole store.", {"lines": ["DELETED ONE", "COLLECTION?"], "accent": 1, "emoji": "🙈"}],
    ["big", "Restore just that. Nothing else changes.", {"lines": ["RESTORE", "JUST THAT."], "accent": 1, "emoji": "🎯"}],
    ["brand", "Here's how, with Sbit.", {"tag": "Restore only what you need."}],
    ["history", "Step one. Open a backup from before you deleted it.", {}],
    ["restore", "Step two. Tick collections only.", {"click": False}],
    ["restore_keep", "Everything you didn't tick stays untouched.", {}],
    ["restore", "Step three. Hit restore.", {"click": True, "fast": True}],
    ["big", "Your collection is back, with its products.", {"lines": ["COLLECTION", "BACK."], "accent": 1, "emoji": "✅"}],
    ["cta", "Restore only what you need. Sbit, free. Link in bio.", {"head": "UNDO IT."}],
], [3, 6], "Deleted one collection? Restore just that 🙈\n\n1. Open a backup from before\n2. Tick collections only\n3. Hit restore\n\nEverything else stays untouched.",
    "Restore one collection without touching the rest 🎯", "b")

# 18 Store owner checklist
add([
    ["hook", "Every Shopify store needs these three safety habits.", {"lines": ["3 safety", "habits"], "italic": "for every Shopify store", "emoji": "✅"}],
    ["big", "Habit one. Automatic backups.", {"lines": ["#1", "Auto backups."], "accent": 1, "emoji": "🔁"}],
    ["toggle", "Turn them on once, and forget.", {}],
    ["big", "Habit two. Back up before every big change.", {"lines": ["#2", "Back up before changes."], "accent": 1, "emoji": "✋"}],
    ["export", "One click export before theme edits or imports.", {}],
    ["big", "Habit three. Know how to restore.", {"lines": ["#3", "Know how to restore."], "accent": 1, "emoji": "🧠"}],
    ["restore", "Pick a backup, tick what you need, restore.", {"click": True}],
    ["brand", "Sbit covers all three.", {"tag": "Back up everything. Restore anytime."}],
    ["cta", "Build the habit. Get Sbit free on the Shopify App Store.", {"head": "Stay safe."}],
], [1, 2], "3 safety habits for every Shopify store ✅\n\n1. Automatic backups\n2. Back up before every big change\n3. Know how to restore",
    "Safety habit #1 for every Shopify store: automatic backups ✅", "c")

# 19 Imported CSV overwrote descriptions
add([
    ["hook", "Your CSV import just overwrote every product description.", {"lines": ["CSV IMPORT", "OVERWROTE", "EVERYTHING"], "accent": 2, "emoji": "📄", "glitch": True}],
    ["big", "Months of copywriting. Replaced in seconds.", {"lines": ["MONTHS OF WORK.", "GONE IN SECONDS."], "accent": 1, "emoji": "😩", "shake": True}],
    ["hours", "Rewriting it all by hand? That's days of work.", {}],
    ["brand", "Or restore it with Sbit.", {"tag": "Restore anytime."}],
    ["history", "Open the backup from before the import.", {}],
    ["restore", "Tick products, and restore.", {"click": True}],
    ["counter", "Every description, back.", {"target": 250, "label": "descriptions back"}],
    ["notifs", "Automatic backups mean there's always a copy from last night.", {}],
    ["cta", "Never lose your work again. Sbit, free. Link in bio.", {"head": "UNDO IMPORTS."}],
], [1, 5], "CSV import overwrote your product descriptions? 📄\n\nRestore them from last night's backup with Sbit, in a few clicks.",
    "Bad CSV import? Restore every description 📄", "b")

# 20 Rebrand
add([
    ["hook", "Rebranding? Start a fresh store without starting from zero.", {"lines": ["Rebranding?"], "italic": "don't start from zero", "emoji": "✨"}],
    ["big", "New name, new look. Same products and content.", {"lines": ["New look.", "Same products."], "accent": 1, "emoji": "🎨"}],
    ["brand", "Sbit moves it all.", {"tag": "Copy your store in minutes."}],
    ["export", "Export your current store.", {}],
    ["upload", "Upload the ZIP to your new store.", {}],
    ["chips", "Choose what to bring: products, collections, pages, files.", {"items": ["Products", "Collections", "Pages", "Files", "Menus", "Metafields"]}],
    ["stores", "Your new brand is ready to launch in minutes.", {}],
    ["three", "New brand. Same catalog. Zero rebuild.", {"items": ["New brand.", "Same catalog.", "Zero rebuild."]}],
    ["cta", "Rebrand faster with Sbit. Free on the Shopify App Store.", {"head": "Launch faster."}],
], [3, 4], "Rebranding? Don't rebuild your store from zero ✨\n\nExport your current store with Sbit, upload it to the new one, and choose what to bring.",
    "Rebrand without rebuilding your store ✨", "a")


if __name__ == "__main__":
    d = os.path.join(os.path.dirname(os.path.abspath(__file__)), "scripts"); os.makedirs(d, exist_ok=True)
    for i, s in enumerate(S):
        font, music, pal = STY[i % len(STY)]
        s.update({"id": f"s{i + 1:02d}", "font": font, "music": list(music), "palette": pal})
        json.dump(s, open(f"{d}/s{i + 1:02d}.json", "w"), indent=1, ensure_ascii=False)
    print(len(S), "scripts written")
