#!/usr/bin/env python3
"""Generate the six scenario pages into scenarios/.  Run: python3 build.py"""
import html
import pathlib

ROOT = pathlib.Path(__file__).parent

SCENARIOS = [
    {
        "slug": "enterprise",
        "title": "AI 企业落地",
        "lead": "从一次流程诊断开始，把 AI 接进日常业务。",
        "pains": ["不知道从哪个流程切入，投入产出算不清", "试点停在演示，没有进入日常工作", "各部门各自尝试，工具与数据互不相通"],
        "solution": "先诊断业务流程与现有算力，筛出最值得做的环节；再用标准化工作流把 Agent 接入现有系统，按部门逐步复用。",
        "cases": [
            ("知识问答 Agent", "企业制度、产品与项目文档", "检索内部资料，给出带出处的回答", "员工自助查询，减少重复答疑"),
            ("流程预审 Agent", "合同、报销、采购等申请单", "按规则预审，标注风险点，补全信息", "审批人只处理需要判断的部分"),
            ("经营分析 Agent", "业务系统中的经营数据", "按固定口径生成周报并提示异常", "管理层按时拿到一致的数据视图"),
        ],
        "hardware": "涉及内部资料与经营数据，通常采用本地推理一体机或私有化部署，数据不出企业。",
    },
    {
        "slug": "aigc",
        "title": "AIGC",
        "lead": "把内容生产从手工作坊变成可复用的流水线。",
        "pains": ["产能依赖个人，交付周期不稳定", "模型与工具更新快，流程难以沉淀", "生成任务吃算力，成本不可控"],
        "solution": "把选题、生成、审核、分发拆成标准工序，由 Agent 串联各类生成模型，并按任务量规划本地与云端算力。",
        "cases": [
            ("脚本与分镜 Agent", "选题与参考素材", "生成脚本，拆分镜头，给出提示词", "可直接进入制作的分镜表"),
            ("批量素材 Agent", "品牌规范与产品信息", "按规范批量生成图文与视频素材", "多尺寸、多版本的成套素材"),
            ("内容审核 Agent", "待发布的内容", "检查品牌规范、敏感内容与事实性问题", "带修改建议的审核结论"),
        ],
        "hardware": "图像与视频生成对显存要求高，可配置本地 GPU 工作站承担日常任务，高峰期调用云端算力。",
    },
    {
        "slug": "finance",
        "title": "金融",
        "lead": "在合规与数据安全的前提下，让 Agent 进入业务一线。",
        "pains": ["数据敏感，公有模型难以直接使用", "文档与审核工作量大，人工处理慢", "结论需要可解释、可追溯"],
        "solution": "全流程私有化部署，Agent 的每一步都保留依据与日志，人在关键节点确认。",
        "cases": [
            ("研报解读 Agent", "研报、公告与财报", "提取要点，对比历史口径，标注出处", "结构化摘要与对比表"),
            ("材料预审 Agent", "申请材料与相关报告", "核对完整性，交叉校验，提示风险点", "供审批人复核的预审意见"),
            ("合规问答 Agent", "监管文件与内部制度", "按条款检索并回答，附上原文", "可追溯的合规答复"),
        ],
        "hardware": "采用全私有化部署，推理服务器置于机构内网，可按要求适配国产化算力。",
    },
    {
        "slug": "supply-chain",
        "title": "供应链 / 供应商",
        "lead": "让采购、库存与供应商协同，少靠表格和电话。",
        "pains": ["供应商信息分散，评估靠经验", "需求与库存脱节，缺货与积压并存", "订单跟进依赖人工催办"],
        "solution": "打通采购、仓储与外部数据，Agent 负责持续跟踪与预警，人负责决策。",
        "cases": [
            ("供应商评估 Agent", "资质、历史履约与外部公开信息", "汇总评分，识别风险信号", "供应商画像与准入建议"),
            ("补货建议 Agent", "销售、库存与在途数据", "预测需求，计算补货量", "可直接审核的补货建议单"),
            ("订单跟进 Agent", "采购订单与物流状态", "跟踪节点，发现延误，发起催办", "异常清单与处理记录"),
        ],
        "hardware": "可部署在企业私有环境并与 ERP、WMS 对接；仓库与产线现场可配置边缘计算设备。",
    },
    {
        "slug": "ecommerce-ads",
        "title": "电商广告",
        "lead": "素材、投放与复盘连成一条线，围绕转化持续迭代。",
        "pains": ["素材消耗快，制作跟不上测试节奏", "多平台多账户，数据口径不一", "复盘滞后，优化靠感觉"],
        "solution": "用 Agent 把素材生产、投放监控与数据复盘串起来，形成每日迭代的闭环。",
        "cases": [
            ("广告素材 Agent", "商品信息与历史高表现素材", "批量生成标题、图片与短视频脚本", "可直接测试的素材组"),
            ("投放监控 Agent", "各平台的投放数据", "按规则巡检，发现异常消耗与衰退素材", "预警与调整建议"),
            ("复盘报告 Agent", "投放与成交数据", "统一口径，做归因分析", "每日与每周复盘报告"),
        ],
        "hardware": "素材生成可用本地 GPU 工作站，大促期间按量调用云端算力。",
    },
    {
        "slug": "global",
        "title": "出海咨询",
        "lead": "用 Agent 降低多语言、多市场运营的门槛。",
        "pains": ["多语言内容与客服的人力成本高", "各市场规则与平台政策不同", "团队分散，信息不同步"],
        "solution": "以本地化、客服与合规三个环节为切入点，按目标市场配置 Agent 与部署方式。",
        "cases": [
            ("本地化 Agent", "中文商品与营销内容", "按目标市场的语言与表达习惯改写", "多语言版本的内容"),
            ("多语言客服 Agent", "海外客户的咨询", "理解问题，检索知识库，起草回复", "经人工确认的多语言答复"),
            ("市场信息 Agent", "目标市场的平台规则与公开法规", "整理要点，跟踪更新", "市场准入清单与变更提醒"),
        ],
        "hardware": "根据目标市场的数据要求选择部署位置，可采用海外云节点与国内私有环境相结合的方式。",
    },
]

PAGE = """<!DOCTYPE html>
<html lang="zh-CN">
<head>
  <meta charset="UTF-8">
  <meta name="viewport" content="width=device-width, initial-scale=1">
  <title>{title}｜蘅桐智算 HENGTONG AI</title>
  <meta name="description" content="{lead}">
  <meta name="theme-color" content="#0a0a0a">
  <link rel="stylesheet" href="../css/site.css">
</head>
<body>

<header class="nav" id="nav">
  <a class="brand" href="../index.html" aria-label="蘅桐智算 首页">
    <span class="brand-cn">蘅桐智算</span>
    <span class="brand-en">HENGTONG AI</span>
  </a>
  <nav class="nav-links mono" aria-label="主导航">
    <a href="../index.html#process">服务</a>
    <a href="../index.html#scenarios">行业场景</a>
    <a href="../index.html#stack">软硬件一体</a>
    <a class="nav-cta" href="../index.html#contact">预约咨询 <span aria-hidden="true">↗</span></a>
  </nav>
</header>

<main>
  <section class="s-hero wrap">
    <div class="ghost" aria-hidden="true">{no}</div>
    <p class="crumb mono"><a href="../index.html#scenarios">行业场景</a> &nbsp;/&nbsp; <span class="red">{no} / 06</span></p>
    <h1><span class="mask"><span>{title}</span></span></h1>
    <p class="lead" data-reveal>{lead}</p>
  </section>

  <section class="section theme-paper">
    <div class="wrap">
      <div class="label mono"><b>01</b><span>行业痛点 / Pain Points</span></div>
      <div class="two">
        <p class="mono" style="color:var(--muted)">落地之前，<br>通常卡在这里。</p>
        <ol class="pains">
{pains}
        </ol>
      </div>
    </div>
  </section>

  <section class="section">
    <div class="wrap">
      <div class="label mono"><b>02</b><span>我们的方案 / Approach</span></div>
      <div class="two">
        <p class="mono" style="color:var(--muted)">通用咨询 → 行业定制<br>→ 全程落地交付</p>
        <p class="big-p" data-reveal>{solution}</p>
      </div>
    </div>
  </section>

  <section class="section" style="padding-top:0">
    <div class="wrap">
      <div class="label mono"><b>03</b><span>典型 Agent 用例 / Use Cases</span></div>
      <div class="tabs" role="group" aria-label="选择用例">
{tabs}
      </div>
{flows}
    </div>
  </section>

  <section class="section theme-paper">
    <div class="wrap">
      <div class="label mono"><b>04</b><span>硬件与部署 / Deployment</span></div>
      <div class="two">
        <p class="mono" style="color:var(--muted)">软硬件一体，<br>一并规划。</p>
        <p class="big-p" data-reveal>{hardware}</p>
      </div>
    </div>
  </section>

  <a class="next" href="{next_slug}.html">
    <i class="fill"></i>
    <span class="mono">下一个场景 — {next_no} / 06</span>
    <strong>{next_title} →</strong>
  </a>

  <section class="section contact">
    <div class="wrap">
      <div class="label mono"><b>05</b><span>预约咨询 / Contact</span></div>
      <h2>
        <span class="mask"><span>聊聊你的业务，</span></span>
        <span class="mask"><span>看 AI 落在哪里<span class="red">。</span></span></span>
      </h2>
      <p style="margin-top:clamp(32px,5vw,64px)"><a class="arrow-link mono" href="../index.html#contact">预约咨询 <i></i></a></p>
    </div>
  </section>
</main>

<footer class="footer">
  <div class="wrap">
    <div class="wordmark" aria-hidden="true"><span>H</span><span>E</span><span>N</span><span>G</span><span>T</span><span>O</span><span>N</span><span>G</span><span class="gap"></span><span>A</span><span>I</span></div>
    <div class="footer-row mono">
      <span>蘅桐智算 · 企业级 AI / Agent 落地咨询</span>
      <span>© 2026 HENGTONG AI</span>
    </div>
  </div>
</footer>

<script src="../js/site.js"></script>
</body>
</html>
"""

FLOW = """      <div class="flow" data-flow="{i}"{hidden}>
        <div class="node"><span class="mono" style="color:var(--muted)">输入 / Input</span><p>{inp}</p></div>
        <i class="wire"></i>
        <div class="node agent"><span class="mono red">{name}</span><p>{act}</p></div>
        <i class="wire"></i>
        <div class="node"><span class="mono" style="color:var(--muted)">输出 / Output</span><p>{out}</p></div>
      </div>"""


def main():
    out_dir = ROOT / "scenarios"
    out_dir.mkdir(exist_ok=True)
    e = html.escape
    for idx, s in enumerate(SCENARIOS):
        nxt = SCENARIOS[(idx + 1) % len(SCENARIOS)]
        pains = "\n".join(
            f'          <li data-reveal><b>{n:02d}</b><span>{e(p)}</span></li>' for n, p in enumerate(s["pains"], 1)
        )
        tabs = "\n".join(
            f'        <button class="chip" data-tab="{i}" aria-pressed="{"true" if i == 0 else "false"}">{e(c[0])}</button>'
            for i, c in enumerate(s["cases"])
        )
        flows = "\n".join(
            FLOW.format(i=i, hidden="" if i == 0 else " hidden", name=e(c[0]), inp=e(c[1]), act=e(c[2]), out=e(c[3]))
            for i, c in enumerate(s["cases"])
        )
        page = PAGE.format(
            title=e(s["title"]), lead=e(s["lead"]), no=f"{idx + 1:02d}", pains=pains, solution=e(s["solution"]),
            tabs=tabs, flows=flows, hardware=e(s["hardware"]),
            next_slug=nxt["slug"], next_no=f"{(idx + 1) % len(SCENARIOS) + 1:02d}", next_title=e(nxt["title"]),
        )
        (out_dir / f'{s["slug"]}.html').write_text(page, encoding="utf-8")
        print("wrote", f'scenarios/{s["slug"]}.html')


if __name__ == "__main__":
    main()
