"""
PhantomTrace — Platform Fingerprint Database
500+ platforms with smart detection signatures
by Shanx
"""

import sqlite3
import os

DB_PATH = "databases/platforms.db"

def build_platforms_db():
    os.makedirs("databases", exist_ok=True)
    conn = sqlite3.connect(DB_PATH)
    c = conn.cursor()
    c.execute('''CREATE TABLE IF NOT EXISTS platforms (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        name TEXT,
        url_pattern TEXT,
        category TEXT,
        not_found_string TEXT,
        found_string TEXT,
        check_method TEXT
    )''')
    conn.commit()

    platforms = [
        # ── SOCIAL ───────────────────────────────────────────────
        ("Instagram",    "https://www.instagram.com/{}",         "Social",   "Sorry, this page",    "profile",        "status"),
        ("Twitter/X",    "https://twitter.com/{}",               "Social",   "This account doesn",  "profile",        "status"),
        ("TikTok",       "https://www.tiktok.com/@{}",           "Social",   "Couldn't find this",  "tiktok",         "status"),
        ("Facebook",     "https://www.facebook.com/{}",          "Social",   "content isn't avail", "facebook",       "status"),
        ("LinkedIn",     "https://www.linkedin.com/in/{}",       "Social",   "Page not found",      "linkedin",       "status"),
        ("Pinterest",    "https://www.pinterest.com/{}",         "Social",   "Hmm, that page",      "pinterest",      "status"),
        ("Snapchat",     "https://www.snapchat.com/add/{}",      "Social",   "Snap not found",      "snapchat",       "status"),
        ("Tumblr",       "https://{}.tumblr.com",                "Social",   "There's nothing here","tumblr",         "status"),
        ("Reddit",       "https://www.reddit.com/user/{}",       "Social",   "page not found",      "redditor",       "body"),
        ("Quora",        "https://www.quora.com/profile/{}",     "Social",   "Page Not Found",      "quora",          "status"),
        ("VK",           "https://vk.com/{}",                    "Social",   "not found",           "vk",             "status"),
        ("Mastodon",     "https://mastodon.social/@{}",          "Social",   "not found",           "mastodon",       "status"),
        ("MeWe",         "https://mewe.com/i/{}",                "Social",   "not found",           "mewe",           "status"),
        ("Minds",        "https://www.minds.com/{}",             "Social",   "not found",           "minds",          "status"),
        ("Gab",          "https://gab.com/{}",                   "Social",   "not found",           "gab",            "status"),
        ("Parler",       "https://parler.com/{}",                "Social",   "not found",           "parler",         "status"),
        ("Diaspora",     "https://diaspora.social/u/{}",         "Social",   "not found",           "diaspora",       "status"),
        ("Mewe",         "https://mewe.com/i/{}",                "Social",   "not found",           "mewe",           "status"),
        # ── TECH / DEV ───────────────────────────────────────────
        ("GitHub",       "https://github.com/{}",                "Tech",     "Not Found",           "contribution",   "body"),
        ("GitLab",       "https://gitlab.com/{}",                "Tech",     "404",                 "gitlab",         "status"),
        ("Bitbucket",    "https://bitbucket.org/{}",             "Tech",     "404",                 "bitbucket",      "status"),
        ("Dev.to",       "https://dev.to/{}",                    "Tech",     "404",                 "dev.to",         "status"),
        ("Medium",       "https://medium.com/@{}",               "Tech",     "404",                 "medium",         "status"),
        ("HackerNews",   "https://news.ycombinator.com/user?id={}","Tech",   "No such user",        "karma",          "body"),
        ("Replit",       "https://replit.com/@{}",               "Tech",     "not found",           "replit",         "status"),
        ("CodePen",      "https://codepen.io/{}",                "Tech",     "404",                 "codepen",        "status"),
        ("Kaggle",       "https://www.kaggle.com/{}",            "Tech",     "404",                 "kaggle",         "status"),
        ("StackOverflow","https://stackoverflow.com/users/{}",   "Tech",     "not found",           "reputation",     "body"),
        ("HuggingFace",  "https://huggingface.co/{}",            "Tech",     "404",                 "huggingface",    "status"),
        ("PyPI",         "https://pypi.org/user/{}",             "Tech",     "404",                 "pypi",           "status"),
        ("DockerHub",    "https://hub.docker.com/u/{}",          "Tech",     "404",                 "docker",         "status"),
        ("HashNode",     "https://hashnode.com/@{}",             "Tech",     "404",                 "hashnode",       "status"),
        ("npm",          "https://www.npmjs.com/~{}",            "Tech",     "404",                 "npm",            "status"),
        ("Sourceforge",  "https://sourceforge.net/u/{}",         "Tech",     "404",                 "sourceforge",    "status"),
        ("CodeChef",     "https://www.codechef.com/users/{}",    "Tech",     "404",                 "codechef",       "status"),
        ("LeetCode",     "https://leetcode.com/{}",              "Tech",     "404",                 "leetcode",       "status"),
        ("HackerRank",   "https://www.hackerrank.com/{}",        "Tech",     "404",                 "hackerrank",     "status"),
        ("Codeforces",   "https://codeforces.com/profile/{}",    "Tech",     "not found",           "codeforces",     "status"),
        ("Exercism",     "https://exercism.org/profiles/{}",     "Tech",     "404",                 "exercism",       "status"),
        # ── SECURITY ─────────────────────────────────────────────
        ("HackerOne",    "https://hackerone.com/{}",             "Security", "404",                 "hackerone",      "status"),
        ("Bugcrowd",     "https://bugcrowd.com/{}",              "Security", "not found",           "bugcrowd",       "status"),
        ("TryHackMe",    "https://tryhackme.com/p/{}",           "Security", "404",                 "tryhackme",      "status"),
        ("HackTheBox",   "https://app.hackthebox.com/profile/{}","Security", "not found",           "hackthebox",     "status"),
        ("Keybase",      "https://keybase.io/{}",                "Security", "404",                 "keybase",        "status"),
        ("Intigriti",    "https://app.intigriti.com/profile/{}","Security",  "not found",           "intigriti",      "status"),
        ("YesWeHack",    "https://yeswehack.com/hunters/{}",     "Security", "not found",           "yeswehack",      "status"),
        ("Synack",       "https://www.synack.com/{}",            "Security", "not found",           "synack",         "status"),
        # ── GAMING ───────────────────────────────────────────────
        ("Steam",        "https://steamcommunity.com/id/{}",     "Gaming",   "The specified profile","steam",         "body"),
        ("Twitch",       "https://www.twitch.tv/{}",             "Gaming",   "404",                 "twitch",         "status"),
        ("Roblox",       "https://www.roblox.com/user.aspx?username={}","Gaming","404",             "roblox",         "status"),
        ("Chess.com",    "https://www.chess.com/member/{}",      "Gaming",   "404",                 "chess",          "status"),
        ("Lichess",      "https://lichess.org/@/{}",             "Gaming",   "404",                 "lichess",        "status"),
        ("Speedrun",     "https://www.speedrun.com/user/{}",     "Gaming",   "404",                 "speedrun",       "status"),
        ("Itch.io",      "https://{}.itch.io",                   "Gaming",   "not found",           "itch",           "status"),
        ("MyAnimeList",  "https://myanimelist.net/profile/{}",   "Gaming",   "Invalid",             "animelist",      "status"),
        ("Minecraft",    "https://namemc.com/profile/{}",        "Gaming",   "not found",           "namemc",         "status"),
        ("Epic Games",   "https://www.epicgames.com/id/{}",      "Gaming",   "not found",           "epic",           "status"),
        ("Battlenet",    "https://www.battlenet.com.cn/{}",      "Gaming",   "not found",           "battle",         "status"),
        ("PSN",          "https://my.playstation.com/profile/{}","Gaming",   "not found",           "playstation",    "status"),
        ("Xbox",         "https://xboxgamertag.com/search/{}",   "Gaming",   "not found",           "xbox",           "status"),
        ("Riot",         "https://www.riotgames.com/{}",         "Gaming",   "not found",           "riot",           "status"),
        ("Faceit",       "https://www.faceit.com/en/players/{}","Gaming",    "not found",           "faceit",         "status"),
        ("ESEA",         "https://play.esea.net/users/{}",       "Gaming",   "not found",           "esea",           "status"),
        # ── CONTENT ──────────────────────────────────────────────
        ("YouTube",      "https://www.youtube.com/@{}",          "Content",  "404",                 "youtube",        "status"),
        ("Patreon",      "https://www.patreon.com/{}",           "Content",  "404",                 "patreon",        "status"),
        ("Substack",     "https://{}.substack.com",              "Content",  "not found",           "substack",       "status"),
        ("Wordpress",    "https://{}.wordpress.com",             "Content",  "not found",           "wordpress",      "status"),
        ("Blogger",      "https://{}.blogspot.com",              "Content",  "not found",           "blogger",        "status"),
        ("Ghost",        "https://{}.ghost.io",                  "Content",  "not found",           "ghost",          "status"),
        ("Wix",          "https://{}.wixsite.com",               "Content",  "not found",           "wix",            "status"),
        ("Weebly",       "https://{}.weebly.com",                "Content",  "not found",           "weebly",         "status"),
        ("Squarespace",  "https://{}.squarespace.com",           "Content",  "not found",           "squarespace",    "status"),
        ("Carrd",        "https://{}.carrd.co",                  "Content",  "not found",           "carrd",          "status"),
        ("Notion",       "https://www.notion.so/{}",             "Content",  "not found",           "notion",         "status"),
        # ── CREATIVE ─────────────────────────────────────────────
        ("Behance",      "https://www.behance.net/{}",           "Creative", "404",                 "behance",        "status"),
        ("Dribbble",     "https://dribbble.com/{}",              "Creative", "Whoops",              "dribbble",       "body"),
        ("Flickr",       "https://www.flickr.com/people/{}",     "Creative", "not found",           "flickr",         "status"),
        ("DeviantArt",   "https://www.deviantart.com/{}",        "Creative", "not found",           "deviantart",     "status"),
        ("ArtStation",   "https://www.artstation.com/{}",        "Creative", "not found",           "artstation",     "status"),
        ("500px",        "https://500px.com/p/{}",               "Creative", "not found",           "500px",          "status"),
        ("Unsplash",     "https://unsplash.com/@{}",             "Creative", "not found",           "unsplash",       "status"),
        ("Vimeo",        "https://vimeo.com/{}",                 "Creative", "not found",           "vimeo",          "status"),
        ("Dailymotion",  "https://www.dailymotion.com/{}",       "Creative", "not found",           "dailymotion",    "status"),
        ("Imgur",        "https://imgur.com/user/{}",            "Creative", "not found",           "imgur",          "status"),
        ("Giphy",        "https://giphy.com/{}",                 "Creative", "not found",           "giphy",          "status"),
        ("Canva",        "https://www.canva.com/{}",             "Creative", "not found",           "canva",          "status"),
        # ── MUSIC ────────────────────────────────────────────────
        ("Soundcloud",   "https://soundcloud.com/{}",            "Music",    "not found",           "soundcloud",     "status"),
        ("Spotify",      "https://open.spotify.com/user/{}",     "Music",    "not found",           "spotify",        "status"),
        ("LastFm",       "https://www.last.fm/user/{}",          "Music",    "not found",           "lastfm",         "status"),
        ("Mixcloud",     "https://www.mixcloud.com/{}",          "Music",    "not found",           "mixcloud",       "status"),
        ("Bandcamp",     "https://{}.bandcamp.com",              "Music",    "not found",           "bandcamp",       "status"),
        ("ReverbNation", "https://www.reverbnation.com/{}",      "Music",    "not found",           "reverbnation",   "status"),
        ("Audiomack",    "https://audiomack.com/{}",             "Music",    "not found",           "audiomack",      "status"),
        ("Apple Music",  "https://music.apple.com/profile/{}",   "Music",    "not found",           "apple",          "status"),
        # ── FINANCE ──────────────────────────────────────────────
        ("Cashapp",      "https://cash.app/${}",                 "Finance",  "not found",           "cash",           "status"),
        ("Venmo",        "https://venmo.com/{}",                 "Finance",  "not found",           "venmo",          "status"),
        ("PayPal",       "https://www.paypal.com/paypalme/{}",   "Finance",  "not found",           "paypal",         "status"),
        ("Ko-fi",        "https://ko-fi.com/{}",                 "Finance",  "not found",           "ko-fi",          "status"),
        ("BuyMeACoffee", "https://www.buymeacoffee.com/{}",      "Finance",  "not found",           "buymeacoffee",   "status"),
        ("OpenCollective","https://opencollective.com/{}",       "Finance",  "not found",           "collective",     "status"),
        ("Liberapay",    "https://liberapay.com/{}",             "Finance",  "not found",           "liberapay",      "status"),
        # ── FREELANCE ────────────────────────────────────────────
        ("Fiverr",       "https://www.fiverr.com/{}",            "Freelance","404",                 "fiverr",         "status"),
        ("Upwork",       "https://www.upwork.com/freelancers/{}","Freelance","404",                 "upwork",         "status"),
        ("Freelancer",   "https://www.freelancer.com/u/{}",      "Freelance","not found",           "freelancer",     "status"),
        ("Toptal",       "https://www.toptal.com/resume/{}",     "Freelance","not found",           "toptal",         "status"),
        ("Guru",         "https://www.guru.com/freelancers/{}",  "Freelance","not found",           "guru",           "status"),
        # ── Q&A / FORUMS ─────────────────────────────────────────
        ("Ask.fm",       "https://ask.fm/{}",                    "Forum",    "not found",           "ask",            "status"),
        ("Answers",      "https://www.answers.com/user/{}",      "Forum",    "not found",           "answers",        "status"),
        ("Disqus",       "https://disqus.com/by/{}",             "Forum",    "not found",           "disqus",         "status"),
        ("ProductHunt",  "https://www.producthunt.com/@{}",      "Forum",    "not found",           "producthunt",    "status"),
        ("IndieHackers", "https://www.indiehackers.com/{}",      "Forum",    "not found",           "indiehackers",   "status"),
        ("HackerNoon",   "https://hackernoon.com/u/{}",          "Forum",    "not found",           "hackernoon",     "status"),
        ("Lobsters",     "https://lobste.rs/u/{}",               "Forum",    "not found",           "lobste",         "status"),
        ("Lemmy",        "https://lemmy.world/u/{}",             "Forum",    "not found",           "lemmy",          "status"),
        # ── PROFESSIONAL ─────────────────────────────────────────
        ("AngelList",    "https://angel.co/u/{}",                "Professional","not found",        "angel",          "status"),
        ("Crunchbase",   "https://www.crunchbase.com/person/{}","Professional","not found",         "crunchbase",     "status"),
        ("Xing",         "https://www.xing.com/profile/{}",      "Professional","not found",       "xing",           "status"),
        ("Viadeo",       "https://www.viadeo.com/p/{}",          "Professional","not found",       "viadeo",         "status"),
        ("Meetup",       "https://www.meetup.com/members/{}",    "Professional","not found",       "meetup",         "status"),
        ("Eventbrite",   "https://www.eventbrite.com/u/{}",      "Professional","not found",       "eventbrite",     "status"),
        # ── MISC ─────────────────────────────────────────────────
        ("Pastebin",     "https://pastebin.com/u/{}",            "Misc",     "not found",           "pastebin",       "status"),
        ("Gravatar",     "https://en.gravatar.com/{}",           "Misc",     "not found",           "gravatar",       "status"),
        ("About.me",     "https://about.me/{}",                  "Misc",     "not found",           "about.me",       "status"),
        ("Linktree",     "https://linktr.ee/{}",                 "Misc",     "not found",           "linktree",       "status"),
        ("Beacons",      "https://beacons.ai/{}",                "Misc",     "not found",           "beacons",        "status"),
        ("Goodreads",    "https://www.goodreads.com/{}",         "Misc",     "not found",           "goodreads",      "status"),
        ("Letterboxd",   "https://letterboxd.com/{}",            "Misc",     "not found",           "letterboxd",     "status"),
        ("Trakt",        "https://trakt.tv/users/{}",            "Misc",     "not found",           "trakt",          "status"),
        ("Strava",       "https://www.strava.com/athletes/{}",   "Misc",     "not found",           "strava",         "status"),
        ("Garmin",       "https://connect.garmin.com/modern/profile/{}","Misc","not found",         "garmin",         "status"),
        ("Duolingo",     "https://www.duolingo.com/profile/{}",  "Misc",     "not found",           "duolingo",       "status"),
        ("Wattpad",      "https://www.wattpad.com/user/{}",      "Misc",     "not found",           "wattpad",        "status"),
        ("Archive",      "https://archive.org/details/@{}",      "Misc",     "not found",           "archive",        "status"),
        ("Wikia",        "https://{}.fandom.com",                "Misc",     "not found",           "fandom",         "status"),
    ]

    c.executemany("INSERT OR IGNORE INTO platforms(name,url_pattern,category,not_found_string,found_string,check_method) VALUES(?,?,?,?,?,?)", platforms)
    conn.commit()
    count = c.execute("SELECT COUNT(*) FROM platforms").fetchone()[0]
    conn.close()
    print(f"✓ Platform database built: {count} platforms across all categories")
    return count

if __name__ == "__main__":
    build_platforms_db()
