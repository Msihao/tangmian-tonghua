# -*- coding: utf-8 -*-
"""生成绘本旁白与互动音的神经语音（edge-tts，免费）。用法：python make_audio.py"""
import asyncio, json, os, sys
import edge_tts

BASE = os.path.dirname(os.path.abspath(__file__))
OUT = os.path.join(BASE, "assets", "audio")
VOICE = "zh-CN-XiaoxiaoNeural"   # 温柔女声，适合讲故事
RATE_NARR = "-8%"                # 旁白稍慢
RATE_LINE = "-4%"                # 互动短语

# 14 页旁白
NARR = {
 "p01": "夏天的池塘边，鸭妈妈坐在稻草窝里，等了好久好久。终于，咔嚓一声，一个蛋裂开了。",
 "p02": "最后一只蛋又大又圆，孵得特别慢。蛋壳打开，出来的是一只灰扑扑的小鸭。他比谁都大，样子也怪。",
 "p03": "鸭场里的公鸡和花猫都笑他：你这么大，这么丑。连哥哥姐姐也说：你走远一点吧。小鸭低下了头。",
 "p04": "他偷偷跑了出去，一直跑到沼泽边。两只野鸭歪着头看他：你长得真有趣。可他们说完就飞走了。",
 "p05": "他找到一间小屋，屋里有炉火，还有一只猫和一只母鸡。母鸡问：你会下蛋吗？猫问：你会拱背吗？他都不会，只好又走了。",
 "p06": "秋天来了，落叶沙沙地响。他一个人走在田埂上，风把绒毛吹得乱七八糟。他想：我该去哪里呢？",
 "p07": "一天傍晚，芦苇上方飞过一群白色的大鸟。她们的脖子又长又直，翅膀白得像雪。小鸭看呆了：她们真美啊。",
 "p08": "冬天到了，湖面结了冰。他缩在芦苇丛里，雪一层一层落下来。他一动也不敢动，只是等着，等着春天。",
 "p09": "一个农夫路过，看见冰边冻僵的小鸭，把他抱回了家。炉火很暖，小鸭慢慢睁开了眼睛。",
 "p10": "农夫家的孩子围过来，想和他玩。他吓坏了，一头撞翻牛奶罐，又扑上了面粉袋。大人们追，他逃。",
 "p11": "春天来了。孩子们在花园里玩，把他放了出来。阳光很暖，风很轻，他一口气跑到了池塘边。",
 "p12": "池塘那头，游来三只美丽的白天鹅。她们的羽毛白得发亮，脖子又细又长。小鸭心里想：我要能像她们一样，就好了。",
 "p13": "他跳进水里，朝她们游过去。忽然，他看见了水里的倒影。那不是一只丑小鸭，是一只白天鹅。原来，他一直在长大。",
 "p14": "天鹅们围过来，用嘴轻轻碰他。岸上的孩子拍着手喊：新来的那只最漂亮！他抬起头，第一次觉得，自己也可以被喜欢。",
}

# 每页 3 个互动点
SPOT = {
 "p01": ["咔嚓，蛋壳裂开了。", "嘎嘎，我是小鸭子。", "妈妈说：我一直在等你。"],
 "p02": ["最后这只蛋，好大呀。", "我好像，和他们不一样。", "妈妈说：你是我的孩子。"],
 "p03": ["你这么大，这么丑。", "猫也笑了：你长得真怪。", "小鸭低下了头。"],
 "p04": ["你长得真有趣。", "他们说完，就飞走了。", "只剩小鸭一个人。"],
 "p05": ["母鸡问：你会下蛋吗？", "猫问：你会拱背吗？", "他都不会，只好走了。"],
 "p06": ["落叶沙沙地响。", "风好冷呀。", "我该去哪里呢？"],
 "p07": ["她们的脖子好长。", "白得像雪一样。", "她们真美啊。"],
 "p08": ["簌簌，下雪了。", "芦苇是我的被子。", "我不走，我等春天。"],
 "p09": ["一双温暖的大手。", "别怕，跟我回家吧。", "阳光照在他身上，暖了一点。"],
 "p10": ["牛奶洒了一地。", "孩子们追着他跑。", "他扑腾着飞了起来。"],
 "p11": ["孩子们在花园里玩。", "蒲公英飞起来了。", "他一口气跑到池塘边。"],
 "p12": ["三只白天鹅游过来了。", "她们的羽毛会发光。", "我要是像她们就好了。"],
 "p13": ["我变成白天鹅啦！", "水里的影子，也这么美。", "原来我一直在长大。"],
 "p14": ["她们轻轻碰了碰他。", "岸上的孩子在拍手。", "新来的那只最漂亮！"],
}

UI = {
 "u_start": "我们开始吧。",
 "u_focus_intro": "小鸭子会从水里冒出来。看到它，就轻轻点一下。",
 "u_hit1": "真快。",
 "u_hit2": "点到了。",
 "u_hit3": "再来一个。",
 "u_miss": "没关系，慢慢来。",
 "u_focus_end": "全都找到了。你的眼睛真亮。",
 "u_drag_intro": "按住小鸭子，慢慢拖到亮着的地方。",
 "u_drag_go": "真好，再往前一点。",
 "u_drag_retry": "再试一次，圈就在旁边。",
 "u_drag_end": "我游到天鹅身边啦。",
 "u_word_intro": "听一听，是哪个字。",
 "u_word_bad": "再试一试。听一听。",
 "u_word_end": "都认对了。记性真好。",
 "u_story_end": "故事讲完了。你找到了每一个亮点。",
 "u_great": "真棒。",
}

CHAR_SENT = {
 "鸭": "鸭。小鸭子，嘎嘎叫。",
 "鹅": "鹅。大白鹅，脖子长。",
 "白": "白。白白的羽毛。",
 "天": "天。蓝蓝的天。",
 "水": "水。清清的湖水。",
 "花": "花。一朵小花。",
 "春": "春。春天来了。",
 "冬": "冬。冬天下雪。",
}

LINES, JOBS = {}, []

for k, t in NARR.items():
    LINES[k] = t
    JOBS.append((k, t, RATE_NARR))
for k, arr in SPOT.items():
    for i, t in enumerate(arr):
        key = "%s_%d" % (k, i + 1)
        LINES[key] = t
        JOBS.append((key, t, RATE_LINE))
for k, t in UI.items():
    LINES[k] = t
    JOBS.append((k, t, RATE_LINE))
for ch, t in CHAR_SENT.items():
    for pre, rate in (("w_", RATE_LINE), ("q_", RATE_LINE)):
        key = pre + ch
        text = t if pre == "w_" else "找一找。%s。" % ch
        LINES[key] = text
        JOBS.append((key, text, rate))


async def synth(sem, key, text, rate):
    path = os.path.join(OUT, key + ".mp3")
    if os.path.exists(path) and os.path.getsize(path) > 3000:
        return key, True
    async with sem:
        for attempt in range(4):
            try:
                comm = edge_tts.Communicate(text, VOICE, rate=rate)
                await comm.save(path)
                if os.path.exists(path) and os.path.getsize(path) > 3000:
                    return key, True
            except Exception as e:
                print("retry", key, e, file=sys.stderr)
                await asyncio.sleep(1.2 + attempt * 0.8)
        return key, False


async def main():
    os.makedirs(OUT, exist_ok=True)
    sem = asyncio.Semaphore(3)
    jobs = [synth(sem, k, t, r) for k, t, r in JOBS]
    results = await asyncio.gather(*jobs)
    bad = [k for k, ok in results if not ok]
    with open(os.path.join(BASE, "lines.js"), "w", encoding="utf-8") as f:
        f.write("const LINES = " + json.dumps(LINES, ensure_ascii=False, indent=1) + ";\n")
    print("done", len(results) - len(bad), "/", len(results), "failed:", bad)


if __name__ == "__main__":
    asyncio.run(main())
