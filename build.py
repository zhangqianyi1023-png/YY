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
            ("企业知识问答", "企业制度、产品与项目文档", "检索内部资料，给出带出处的回答", "员工自助查询，减少重复答疑"),
            ("流程智能预审", "合同、报销、采购等申请单", "按规则预审，标注风险点，补全信息", "审批人只处理需要判断的部分"),
            ("经营分析周报", "业务系统中的经营数据", "按固定口径生成周报并提示异常", "管理层按时拿到一致的数据视图"),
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
            ("脚本与分镜生成", "选题与参考素材", "生成脚本，拆分镜头，给出提示词", "可直接进入制作的分镜表"),
            ("素材批量生成", "品牌规范与产品信息", "按规范批量生成图文与视频素材", "多尺寸、多版本的成套素材"),
            ("内容合规审核", "待发布的内容", "检查品牌规范、敏感内容与事实性问题", "带修改建议的审核结论"),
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
            ("研报要点提取", "研报、公告与财报", "提取要点，对比历史口径，标注出处", "结构化摘要与对比表"),
            ("授信材料预审", "申请材料与相关报告", "核对完整性，交叉校验，提示风险点", "供审批人复核的预审意见"),
            ("合规条款问答", "监管文件与内部制度", "按条款检索并回答，附上原文", "可追溯的合规答复"),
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
            ("供应商评估画像", "资质、历史履约与外部公开信息", "汇总评分，识别风险信号", "供应商画像与准入建议"),
            ("智能补货建议", "销售、库存与在途数据", "预测需求，计算补货量", "可直接审核的补货建议单"),
            ("订单延误预警", "采购订单与物流状态", "跟踪节点，发现延误，发起催办", "异常清单与处理记录"),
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
            ("广告素材生成", "商品信息与历史高表现素材", "批量生成标题、图片与短视频脚本", "可直接测试的素材组"),
            ("投放异常监控", "各平台的投放数据", "按规则巡检，发现异常消耗与衰退素材", "预警与调整建议"),
            ("投放归因复盘", "投放与成交数据", "统一口径，做归因分析", "每日与每周复盘报告"),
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
            ("内容本地化", "中文商品与营销内容", "按目标市场的语言与表达习惯改写", "多语言版本的内容"),
            ("多语言客服", "海外客户的咨询", "理解问题，检索知识库，起草回复", "经人工确认的多语言答复"),
            ("市场准入跟踪", "目标市场的平台规则与公开法规", "整理要点，跟踪更新", "市场准入清单与变更提醒"),
        ],
        "hardware": "根据目标市场的数据要求选择部署位置，可采用海外云节点与国内私有环境相结合的方式。",
    },
]


# 每个场景的扩充内容。「推演」是按行业常见情况写的示意过程，不是真实客户案例，页面上有标注。
EXTRA = {
    "enterprise": {
        "deliver": ['流程诊断报告与环节优先级清单', '接入现有系统的知识问答、流程预审与经营分析应用', '按公司制度配置的规则库与权限设置', '使用手册、管理员培训与上线后的运行支持'],
        "prepare": ['一位业务负责人与一位 IT 对接人', '相关流程的制度文件与历史单据样本', 'OA、ERP 等系统的接口或数据导出方式'],
        "pain_desc": ["可做的事很多，但哪一件能在一个季度内看到变化，没有人说得清。", "演示效果不错，却没有接进系统与权限，员工用过一次就回到老办法。", "市场部、法务部、财务部各买各的工具，知识与数据留在各自的角落里。"],
        "steps": [("诊断", "访谈业务负责人，盘点流程、数据与现有算力，按投入和见效速度给环节排序。"), ("定制", "只选一到两个环节先做，把 Agent 接入现有的办公系统、权限和审批流。"), ("交付", "上线后跟踪真实使用情况，稳定下来再把同一套工作流复制到下一个部门。")],
        "story": {
            "who": "一家三百人规模的装备制造企业",
            "before": "法务与采购每周要过几十份供应商合同。多数条款是标准的，但每一份都要有人从头读到尾，业务部门常常为一个签字等上好几天。",
            "flow": [("起点", "诊断发现，合同审阅里大部分时间花在核对标准条款上，真正需要判断的只有少数几条。"), ("试点", "负责流程智能预审的 Agent 先在采购合同上运行，逐条对照公司的合同范本，标出偏离的条款和缺失的附件。"), ("磨合", "法务把每一次改判都反馈回去，规则库随之修正。两类人的分工逐渐清晰：Agent 读全文，人看标红。"), ("复用", "同一套工作流换上新的规则，接着用在报销单和采购申请上，不必重新搭建。")],
            "after": "审批人打开的不再是一份原始合同，而是一份标好重点的预审意见。",
            "metrics": ["单份合同的审阅时长", "需要人工判断的条款占比", "业务部门的等待时间"],
        },
        "deploy": [("部署方式", "本地推理一体机，或企业私有云"), ("数据边界", "合同与经营数据不出企业内网"), ("对接系统", "OA、ERP、文档库与统一身份认证")],
    },
    "aigc": {
        "deliver": ['现有内容生产流程的工序拆解与瓶颈分析', '脚本分镜、批量素材与内容审核三套工作流', '写入流程的品牌规范与审核标准', '本地与云端的算力配置方案及部署调试'],
        "prepare": ['品牌规范手册与过往的优质素材', '一次完整生产任务的流程记录', '内容负责人参与审核标准的校准'],
        "pain_desc": ["关键环节握在少数几个人手里，人一忙，整条线就慢下来。", "上个月刚调顺的流程，这个月换了模型又得重来，经验留不下来。", "任务一多就排队，临时加云资源，账单到月底才看得清。"],
        "steps": [("诊断", "把现有的内容生产拆成工序，找出最耗人、最容易返工的那几步。"), ("定制", "为每道工序配置 Agent 与合适的生成模型，品牌规范和审核标准写进流程。"), ("交付", "按日常与高峰的任务量规划本地和云端算力，流程随模型更新持续维护。")],
        "story": {
            "who": "一支二十人的品牌内容团队",
            "before": "每次新品上市都要在两周内交出上百条图文和短视频。脚本、分镜、出图、改图全靠人接力，最后几天总在通宵。",
            "flow": [("起点", "把一次上市任务完整记录下来，发现一半以上的时间花在改尺寸、换文案、对规范这类重复劳动上。"), ("试点", "负责脚本与分镜生成的 Agent 先接手初稿，创意负责人只做取舍和修改，不再从空白页开始。"), ("磨合", "负责素材批量生成的 Agent 按品牌规范一次生成多个尺寸和版本，审核 Agent 先过一遍再交给人看。"), ("复用", "这条流水线沉淀为模板，下一次上市只需要换产品信息和参考素材。")],
            "after": "团队的时间从执行挪到判断上：哪一版更好，哪个方向值得继续。",
            "metrics": ["单条素材的制作周期", "一次通过审核的比例", "每条素材的算力成本"],
        },
        "deploy": [("部署方式", "本地 GPU 工作站，加云端弹性算力"), ("数据边界", "品牌素材与未发布内容留在本地"), ("对接系统", "素材库、项目管理工具与发布平台")],
    },
    "finance": {
        "deliver": ['与业务、合规、科技三方确认的数据与流程边界', '部署在内网的研报提取、材料预审与合规问答应用', '带原文出处的输出与完整的操作日志', '合规复核所需的测试记录与说明文档'],
        "prepare": ['脱敏后的材料样本与现行审批规则', '内网部署环境或硬件采购计划', '业务、合规与科技三方的对接人'],
        "pain_desc": ["客户信息与交易数据不能离开机构，现成的公有服务用不上。", "研报、公告、申请材料每天成批到来，靠人逐页读，慢，也容易漏。", "一个没有出处的结论，在风控与合规面前等于没有结论。"],
        "steps": [("诊断", "与业务、合规、科技三方一起确认边界：哪些数据可用，哪些节点必须由人确认。"), ("定制", "在机构内网完成部署，Agent 的每一步输出都附带原文出处并写入日志。"), ("交付", "先在一条业务线试运行，由合规复核通过后，再扩展到其他条线。")],
        "story": {
            "who": "一家区域性银行的授信审批部门",
            "before": "一笔对公授信的申请材料有上百页。审批人要先花大半天核对材料是否齐全、数字是否一致，然后才开始真正的判断。",
            "flow": [("起点", "梳理审批流程后确认，完整性核对与交叉校验占去了审批人最多的时间，而这部分规则是明确的。"), ("试点", "负责授信材料预审的 Agent 部署在行内网络，逐项核对清单，比对报表之间的勾稽关系，列出疑点。"), ("磨合", "每一条疑点都链接到原始页码。审批人可以采纳，也可以驳回，两种操作都留下记录。"), ("复用", "审批人确认过的判断沉淀为规则，同一套做法延伸到贷后检查。")],
            "after": "审批人的第一步不再是翻材料，而是直接看一份带出处的预审意见。",
            "metrics": ["单笔材料的预审时长", "疑点提示被采纳的比例", "结论可追溯到原文的比例"],
        },
        "deploy": [("部署方式", "全私有化，推理服务器置于机构内网"), ("数据边界", "数据不出内网，全程留痕可审计"), ("对接系统", "信贷系统、文档影像平台，可适配国产化算力")],
    },
    "supply-chain": {
        "deliver": ['订单全流程的信息断点梳理', '供应商评估、补货建议与订单预警三项应用', '按物料重要程度分级的预警规则', '与 ERP、WMS 的接口对接及运行监控'],
        "prepare": ['ERP、WMS 的数据接口或导出权限', '近期的订单、库存与履约记录', '采购与计划人员参与预警规则的校准'],
        "pain_desc": ["资质在一个系统，履约记录在另一个表格，判断一家供应商要问好几个人。", "销售在催货，仓库却堆着卖不动的型号，两边看的不是同一组数字。", "一张订单从下单到入库要打十几通电话，哪一步卡住了没人第一时间知道。"],
        "steps": [("诊断", "沿着一张订单走完全程，标出信息断点，以及只能靠人盯的环节。"), ("定制", "打通 ERP、仓储与物流数据，Agent 负责持续跟踪并给出建议。"), ("交付", "预警规则与业务一起校准，决定权始终留在采购和计划人员手里。")],
        "story": {
            "who": "一家有两百多家供应商的消费电子制造商",
            "before": "计划员每天早上的第一件事是导出三张表，手工比对在途订单与库存。等发现某个物料要断料，往往已经来不及调整。",
            "flow": [("起点", "跟随几张典型订单走了一遍，发现延误信号其实早就出现在物流状态里，只是没有人持续在看。"), ("试点", "负责订单延误预警的 Agent 接入采购订单与物流节点，每天巡检，把有延误风险的订单列成清单。"), ("磨合", "计划员反馈哪些预警有用、哪些是噪音，阈值按物料的重要程度分级调整。"), ("复用", "同一套数据底座接着支撑补货建议，供应商评估也用上了积累下来的履约记录。")],
            "after": "计划员早上看到的是一份已经排好优先级的异常清单。",
            "metrics": ["从延误发生到被发现的时间", "缺货与积压的次数", "每张订单的人工跟进次数"],
        },
        "deploy": [("部署方式", "企业私有环境，现场可配边缘计算设备"), ("数据边界", "采购价格与供应商数据留在企业内部"), ("对接系统", "ERP、WMS、物流平台与供应商门户")],
    },
    "ecommerce-ads": {
        "deliver": ['各平台统一后的数据口径与指标定义', '素材生成、投放监控与归因复盘三项应用', '每日复盘报告模板与预警规则', '素材库对接及算力配置'],
        "prepare": ['各投放平台的数据授权', '商品信息与历史投放素材', '投手参与规则与报告模板的确认'],
        "pain_desc": ["一组素材跑上几天就衰退，设计团队永远在赶下一批。", "每个平台对点击和转化的定义都不一样，汇总一次要对半天的数。", "等周报出来，预算已经花掉了；调整的依据常常只是印象。"],
        "steps": [("诊断", "梳理从选品、素材到投放、复盘的完整链路，统一各平台的数据口径。"), ("定制", "素材、监控、复盘三个 Agent 分别接入素材库和各平台的投放数据。"), ("交付", "建立每日迭代的节奏：早上看复盘，白天调投放，晚上备好新素材。")],
        "story": {
            "who": "一个在三个平台同时投放的家居品牌",
            "before": "投手每天在几个后台之间来回切换。表现下滑的素材往往要多烧一两天预算才被换掉，而新素材要排队等设计。",
            "flow": [("起点", "对齐三个平台的数据口径后，第一次能在一张表里看清每一条素材的真实表现。"), ("试点", "负责投放异常监控的 Agent 按规则巡检，在素材开始衰退时就发出提醒，并附上调整建议。"), ("磨合", "负责广告素材生成的 Agent 参考历史高表现素材批量生成新版本，投手从中挑选，再决定测试哪些。"), ("复用", "负责投放归因复盘的 Agent 每天生成归因分析，结论直接成为第二天生成素材的输入。")],
            "after": "素材、投放和复盘不再是三件事，而是一个每天转一圈的循环。",
            "metrics": ["从素材衰退到被替换的时间", "每周可测试的素材数量", "复盘报告的产出时效"],
        },
        "deploy": [("部署方式", "本地 GPU 工作站，大促期间调用云端算力"), ("数据边界", "投放数据与成交数据由企业自己掌握"), ("对接系统", "各平台的投放后台、素材库与订单系统")],
    },
    "global": {
        "deliver": ['目标市场的内容、客服、合规工作量评估', '内容本地化、多语言客服与市场准入跟踪三项应用', '按市场配置的语言风格、知识库与规则清单', '符合当地数据要求的部署方案'],
        "prepare": ['目标市场清单与现有商品内容', '客服历史对话与常见问题', '熟悉当地市场的同事参与抽检'],
        "pain_desc": ["每进入一个新市场，就要再配一组懂当地语言的人。", "同一款商品，在不同国家要满足不同的标签、认证与平台要求。", "国内与海外隔着时差，一个问题来回确认就是一两天。"],
        "steps": [("诊断", "按目标市场梳理内容、客服、合规三条线的工作量与风险点。"), ("定制", "为每个市场配置语言风格、知识库与规则清单，关键回复由人确认。"), ("交付", "根据当地的数据要求确定部署位置，新增市场时复用同一套流程。")],
        "story": {
            "who": "一家准备从东南亚扩展到欧洲的消费品牌",
            "before": "商品详情页靠外包翻译，客服邮件攒到第二天由国内团队统一回复。欧洲站点筹备了两个月，卡在一份没人能说全的准入清单上。",
            "flow": [("起点", "把三条线拆开来看：内容本地化的量最大，客服对时效最敏感，合规的风险最高。"), ("试点", "负责内容本地化的 Agent 先处理商品内容，按目标市场的表达习惯改写，由当地同事抽检。"), ("磨合", "负责多语言客服的 Agent 起草回复，海外团队确认后发出；常见问题逐步沉淀进知识库。"), ("复用", "负责市场准入跟踪的 Agent 持续关注平台规则的变化。到开下一个国家时，三条线都已有现成的流程。")],
            "after": "开拓一个新市场，从重新组建一支团队，变成在现有流程里新增一份配置。",
            "metrics": ["新市场内容的上线周期", "客服的首次响应时间", "准入清单的覆盖与更新及时度"],
        },
        "deploy": [("部署方式", "海外云节点与国内私有环境相结合"), ("数据边界", "按目标市场的数据要求分区存放"), ("对接系统", "电商平台、客服系统与商品信息库")],
    },
}

CSS = """
  * { box-sizing: border-box; margin: 0; padding: 0; }
  html { scroll-behavior: smooth; }
  body { background: #0f111f; color: #f1f3ff; font-family: -apple-system, BlinkMacSystemFont, "PingFang SC", "Helvetica Neue", "Microsoft YaHei", sans-serif; -webkit-font-smoothing: antialiased; overflow-x: hidden; }
  a { color: inherit; text-decoration: none; }
  body::before { content: ""; position: fixed; inset: 0; z-index: -3; pointer-events: none; background: radial-gradient(70vw 50vh at 50% -8%, rgba(96, 124, 255, .19), transparent 70%), radial-gradient(60vw 46vh at 100% 100%, rgba(108, 117, 255, .1), transparent 70%); }
  ul, ol { list-style: none; }
  .wrap { max-width: 1720px; margin: 0 auto; padding-left: clamp(20px, 5vw, 96px); padding-right: clamp(20px, 5vw, 96px); }
  .sec { padding: clamp(56px, 9vh, 104px) 0; }
  .rv { opacity: 0; transform: translateY(28px); transition: opacity 1s cubic-bezier(.16,1,.3,1), transform 1s cubic-bezier(.16,1,.3,1); }
  .rv.in { opacity: 1; transform: none; }

  .top { display: flex; align-items: center; justify-content: space-between; padding-top: 22px; padding-bottom: 22px; }
  .brand b { display: block; font-size: 21px; letter-spacing: .06em; }
  .brand i { display: block; font-style: normal; font-size: 9px; font-weight: 600; letter-spacing: .36em; margin-top: 5px; }
  .top nav { display: flex; gap: 2px; padding: 5px; border-radius: 999px; background: rgba(255, 255, 255, .14); backdrop-filter: blur(16px); -webkit-backdrop-filter: blur(16px); }
  .top nav a { padding: 8px 18px; border-radius: 999px; font-size: 14px; color: #cbd0e3; transition: background .3s, color .3s; }
  .top nav a:hover, .top nav a.on { background: rgba(255, 255, 255, .14); color: #fff; }
  .cta-top { padding: 10px 20px; border-radius: 999px; font-size: 13.5px; font-weight: 600; background: #f5f6fb; color: #0d0f1b; transition: background .3s; }
  .cta-top:hover { background: #fff; }

  .btn { display: inline-block; padding: 11px 24px; border-radius: 999px; font-size: 15px; font-weight: 500; }
  .btn.primary { position: relative; overflow: hidden; color: #fff; background: linear-gradient(180deg, rgba(255, 255, 255, .26), rgba(170, 190, 255, .12) 55%, rgba(120, 146, 255, .2)); box-shadow: inset 0 1px 0 rgba(255, 255, 255, .45), inset 0 0 0 1px rgba(255, 255, 255, .2), 0 8px 26px rgba(70, 100, 255, .22); transition: box-shadow .4s, transform .4s cubic-bezier(.2,.8,.2,1); }
  .btn.primary::before { content: ""; position: absolute; top: 0; bottom: 0; left: -60%; width: 45%; background: linear-gradient(100deg, transparent, rgba(255, 255, 255, .38), transparent); transform: skewX(-18deg); transition: left .9s cubic-bezier(.2,.8,.2,1); pointer-events: none; }
  .btn.primary:hover::before { left: 120%; }
  .btn.primary:hover { transform: translateY(-1px); box-shadow: inset 0 1px 0 rgba(255, 255, 255, .6), inset 0 0 0 1px rgba(255, 255, 255, .3), 0 10px 34px rgba(80, 112, 255, .36); }
  .btn.ghost { color: #cbd0e3; box-shadow: inset 0 0 0 1px rgba(255, 255, 255, .14); transition: background .3s, color .3s; }
  .btn.ghost:hover { background: rgba(255, 255, 255, .15); color: #fff; }
  .cta { display: flex; flex-wrap: wrap; justify-content: center; gap: 14px; margin-top: clamp(28px, 4.4vh, 44px); }

  /* 首屏：场景图从页面顶端铺满整屏宽度，垫在导航和标题后面，底部渐隐进页面底色 */
  .dtop { position: relative; isolation: isolate; overflow: hidden; }
  .dtop > img { position: absolute; left: 0; top: 0; z-index: -2; width: 100%; height: 100%; object-fit: cover; object-position: 50% 40%; opacity: .9; animation: zoom 14s cubic-bezier(.2,.6,.2,1) both; }
  @keyframes zoom { from { transform: scale(1.08); } to { transform: none; } }
  .dtop::before { content: ""; position: absolute; inset: 0; z-index: -1; background:
      linear-gradient(180deg, rgba(15, 17, 31, .72) 0%, rgba(15, 17, 31, .28) 22%, rgba(15, 17, 31, .34) 52%, rgba(15, 17, 31, .6) 100%),
      radial-gradient(62% 52% at 50% 46%, rgba(15, 17, 31, .62), transparent 72%); }
  .dtop > img, .dtop::before { -webkit-mask-image: linear-gradient(180deg, #000 0, #000 52%, transparent 97%); mask-image: linear-gradient(180deg, #000 0, #000 52%, transparent 97%); }
  .dtop { padding-bottom: clamp(16px, 3vh, 36px); }
  .dhero { display: flex; flex-direction: column; align-items: center; justify-content: center; text-align: center; min-height: clamp(380px, 58vh, 560px); padding: clamp(36px, 6vh, 72px) 0 clamp(48px, 8vh, 96px); }
  .crumb { display: inline-block; padding: 6px 14px; border-radius: 999px; background: rgba(255, 255, 255, .12); backdrop-filter: blur(12px); -webkit-backdrop-filter: blur(12px); font-size: 13.5px; color: #e4e8fa; }
  .crumb a:hover { color: #fff; }
  .dhero h1 { margin-top: 22px; font-size: clamp(40px, 5.4vw, 80px); font-weight: 600; line-height: 1.1; letter-spacing: .01em; color: #fff; text-shadow: 0 2px 30px rgba(9, 11, 22, .5); }
  .dhero .lead { max-width: 30em; margin: 18px auto 0; font-size: clamp(16px, 1.4vw, 20px); line-height: 1.7; color: #e9ecf8; text-shadow: 0 1px 18px rgba(9, 11, 22, .6); }
  .dtop .btn.ghost { background: rgba(255, 255, 255, .08); color: #f1f3ff; box-shadow: inset 0 0 0 1px rgba(255, 255, 255, .28); backdrop-filter: blur(12px); -webkit-backdrop-filter: blur(12px); }
  .dtop .top nav { background: rgba(17, 20, 34, .45); }
  .facts { display: grid; grid-template-columns: repeat(3, 1fr); border-radius: 22px; background: rgba(27, 30, 49, .72); backdrop-filter: blur(18px); -webkit-backdrop-filter: blur(18px); box-shadow: inset 0 0 0 1px rgba(255, 255, 255, .13); }
  .facts > div { padding: clamp(18px, 1.8vw, 26px) clamp(20px, 2.2vw, 34px); }
  .facts > div + div { border-left: 1px solid rgba(255, 255, 255, .14); }
  .facts small { display: block; font-size: 13px; color: #afb5cc; }
  .facts b { display: block; margin-top: 6px; font-size: clamp(15px, 1.2vw, 17px); font-weight: 500; line-height: 1.5; color: #f5f6fb; }

  /* 交付清单：左边是我们交付的，右边是需要客户准备的 */
  .lists { display: grid; grid-template-columns: 1.25fr .75fr; gap: clamp(14px, 1.4vw, 22px); }
  .lists > div { padding: clamp(26px, 2.6vw, 44px); border-radius: 28px; background: linear-gradient(180deg, #23273e, #1b1e31); box-shadow: inset 0 0 0 1px rgba(255, 255, 255, .13); }
  .lists > div + div { background: #1c1f32; }
  .lists h3 { font-size: clamp(18px, 1.5vw, 22px); font-weight: 600; color: #f5f6fb; }
  .lists ol { margin-top: 8px; }
  .lists li { display: grid; grid-template-columns: 34px minmax(0, 1fr); align-items: baseline; padding: 16px 0; font-size: clamp(15px, 1.15vw, 17px); line-height: 1.6; color: #dfe3f5; }
  .lists li + li { border-top: 1px solid rgba(255, 255, 255, .12); }
  .lists li i { font-style: normal; font-size: 13px; font-variant-numeric: tabular-nums; color: #979db4; }
  .lists li:last-child { padding-bottom: 0; }
  .shead p.wide { max-width: 40em; margin-left: auto; margin-right: auto; line-height: 1.75; }

  .shead { text-align: center; margin-bottom: clamp(32px, 5.4vh, 54px); }
  .shead h2 { font-size: clamp(30px, 3.34vw, 48px); font-weight: 600; line-height: 1.17; letter-spacing: -.01em; color: #f5f6fb; }
  .shead h2, .shead p { text-wrap: balance; }
  .nb { white-space: nowrap; }
  .shead p { margin-top: 12px; font-size: clamp(14px, 1.12vw, 16px); line-height: 1.5; color: rgba(255, 255, 255, .65); }

  .cards { display: grid; grid-template-columns: repeat(3, 1fr); gap: clamp(14px, 1.4vw, 22px); }
  .card { position: relative; overflow: hidden; display: flex; flex-direction: column; min-height: clamp(250px, 33vh, 300px); padding: clamp(26px, 2.4vw, 40px); border-radius: 28px; background: linear-gradient(180deg, #23273e, #1b1e31); box-shadow: inset 0 0 0 1px rgba(255, 255, 255, .13); transition: transform .6s cubic-bezier(.2,.8,.2,1); }
  .card::before { content: ""; position: absolute; inset: 0; background: radial-gradient(60% 55% at 78% 108%, hsl(var(--h, 225) 80% 62% / .24), transparent 70%); opacity: .5; transition: opacity .5s; pointer-events: none; }
  .card:hover { transform: scale(1.018); }
  .card:hover::before { opacity: .9; }
  .card > * { position: relative; }
  .no { align-self: flex-start; padding: 6px 13px; border-radius: 999px; background: rgba(255, 255, 255, .14); font-size: 13px; font-weight: 500; color: #cbd0e3; }
  .card h3 { margin-top: auto; padding-top: 26px; font-size: clamp(20px, 1.8vw, 27px); font-weight: 600; line-height: 1.36; letter-spacing: -.01em; color: #f5f6fb; }

  .card p { margin-top: 12px; font-size: clamp(14.5px, 1.08vw, 16px); line-height: 1.75; color: #b8bed3; }
  .trio { display: grid; grid-template-columns: repeat(3, 1fr); margin-top: clamp(32px, 5vh, 52px); border-radius: 28px; background: linear-gradient(180deg, #23273e, #1b1e31); box-shadow: inset 0 0 0 1px rgba(255, 255, 255, .13); }
  .trio > div { padding: clamp(24px, 2.4vw, 38px); }
  .trio > div + div { border-left: 1px solid rgba(255, 255, 255, .14); }
  .trio small { display: block; font-size: 13px; color: #afb5cc; }
  .trio b { display: block; margin-top: 10px; font-size: clamp(17px, 1.4vw, 20px); font-weight: 600; color: #f5f6fb; }
  .trio p { margin-top: 10px; font-size: clamp(14.5px, 1.08vw, 16px); line-height: 1.75; color: #b8bed3; }
  .trio.kv b { margin-top: 8px; font-size: clamp(16px, 1.25vw, 18px); font-weight: 500; line-height: 1.5; }

  /* 场景推演：左边是背景，右边是四个阶段，底部是衡量指标 */
  .story { display: grid; grid-template-columns: .82fr 1.18fr; border-radius: 28px; background: linear-gradient(180deg, #23273e, #1b1e31); box-shadow: inset 0 0 0 1px rgba(255, 255, 255, .13); overflow: hidden; }
  .story > * { padding: clamp(26px, 3vw, 52px); }
  .story .bg { display: flex; flex-direction: column; background: radial-gradient(90% 70% at 0% 0%, rgba(96, 128, 255, .16), transparent 70%); }
  .story h3 { margin-top: 22px; font-size: clamp(22px, 2.1vw, 32px); font-weight: 600; line-height: 1.3; letter-spacing: -.01em; color: #f5f6fb; }
  .story .bg p { margin-top: 16px; font-size: clamp(15px, 1.12vw, 16.5px); line-height: 1.85; color: #b8bed3; }
  .story .after { margin-top: auto; padding-top: 28px; }
  .story .after small { display: block; margin-bottom: 8px; padding-top: 22px; border-top: 1px solid rgba(255, 255, 255, .15); font-size: 13px; color: #afb5cc; }
  .story .after b { font-size: clamp(16px, 1.3vw, 19px); font-weight: 500; line-height: 1.65; color: #e4e8fa; }
  .tl { position: relative; display: grid; gap: clamp(20px, 2.6vh, 30px); margin: 0; align-content: center; border-left: 1px solid rgba(255, 255, 255, .14); }
  .tl li { position: relative; display: grid; grid-template-columns: 60px minmax(0, 1fr); column-gap: 20px; align-items: start; }
  .tl li + li { padding-top: clamp(20px, 2.6vh, 30px); border-top: 1px solid rgba(255, 255, 255, .1); }
  .tl .no { justify-self: start; }
  .tl p { padding-top: 3px; font-size: clamp(15px, 1.15vw, 17px); line-height: 1.8; color: #cbd0e3; }
  .mets { grid-column: 1 / -1; display: flex; flex-wrap: wrap; align-items: center; gap: 10px 12px; padding-top: 22px !important; padding-bottom: 22px !important; border-top: 1px solid rgba(255, 255, 255, .14); }
  .mets small { margin-right: 6px; font-size: 13px; color: #afb5cc; }
  .mets span { padding: 7px 15px; border-radius: 999px; background: rgba(255, 255, 255, .13); font-size: 14px; color: #cbd0e3; }
  .fine { margin-top: 16px; text-align: center; font-size: 13px; color: #979db4; }

  .say { max-width: 26em; margin: 0 auto; text-align: center; font-size: clamp(20px, 2vw, 30px); font-weight: 500; line-height: 1.6; color: #e4e8fa; }

  .stage { padding: clamp(18px, 2.4vw, 40px); border-radius: 28px; background: radial-gradient(rgba(255, 255, 255, .14) 1px, transparent 1.5px) 0 0 / 22px 22px, #1c1f32; box-shadow: inset 0 0 0 1px rgba(255, 255, 255, .13); display: grid; gap: clamp(12px, 1.8vh, 20px); }
  .srow { display: grid; grid-template-columns: 1fr auto 1.2fr auto 1fr; align-items: center; }
  .snode { padding: clamp(14px, 1.3vw, 20px) clamp(16px, 1.5vw, 24px); border-radius: 18px; background: #292d45; font-size: clamp(14px, 1.08vw, 16px); line-height: 1.6; color: #cacee0; }
  .snode small { display: block; margin-bottom: 4px; font-size: 12.5px; color: #a2a8be; }
  .snode.ag { background: #383f6b; color: #c9d1f2; }
  .snode.ag b { display: block; margin-bottom: 4px; font-size: clamp(16px, 1.3vw, 19px); font-weight: 600; color: #fff; }
  .snode.out { color: #f5f6fb; }
  .sline { position: relative; width: clamp(18px, 3vw, 56px); height: 1px; background: rgba(255, 255, 255, .2); }
  .sline::after { content: ""; position: absolute; top: -2.5px; left: 0; width: 6px; height: 6px; border-radius: 50%; background: #fff; box-shadow: 0 0 10px #8fb4ff; animation: sdot 2.6s linear infinite; animation-delay: var(--d, 0s); }
  @keyframes sdot { 0% { left: 0; opacity: 0; } 15%, 85% { opacity: 1; } 100% { left: calc(100% - 6px); opacity: 0; } }

  .next { position: relative; overflow: hidden; display: flex; align-items: center; justify-content: space-between; gap: 20px; padding: clamp(26px, 3vw, 48px); border-radius: 28px; background: linear-gradient(180deg, #23273e, #1b1e31); box-shadow: inset 0 0 0 1px rgba(255, 255, 255, .13); transition: box-shadow .5s; }
  .next:hover { box-shadow: inset 0 0 0 1px rgba(170, 190, 255, .35); }
  .next small { display: block; margin-bottom: 10px; font-size: 13.5px; color: #afb5cc; }
  .next b { font-size: clamp(24px, 2.6vw, 40px); font-weight: 600; color: #f5f6fb; }
  .next i { flex: none; width: 46px; height: 46px; border-radius: 50%; display: grid; place-items: center; font-style: normal; font-size: 18px; color: #f5f6fb; background: rgba(255, 255, 255, .14); transition: background .4s, color .4s, transform .5s cubic-bezier(.2,.8,.2,1); }
  .next:hover i { background: #f5f6fb; color: #0d0f1b; transform: translateX(5px); }

  footer { margin-top: clamp(20px, 4vh, 48px); font-size: 13px; color: #b8bed3; }
  footer .wrap { display: flex; justify-content: space-between; flex-wrap: wrap; gap: 12px; padding-top: 26px; padding-bottom: 30px; border-top: 1px solid rgba(255, 255, 255, .15); }

  @media (max-width: 900px) {
    .top nav { display: none; }
    .cards, .trio, .story, .lists, .facts { grid-template-columns: 1fr; } .facts > div + div { border-left: 0; border-top: 1px solid rgba(255, 255, 255, .14); } .card { min-height: 0; } .card h3 { padding-top: 40px; }
    .trio > div + div { border-left: 0; border-top: 1px solid rgba(255, 255, 255, .14); } .tl { border-left: 0; border-top: 1px solid rgba(255, 255, 255, .14); }
    .srow { grid-template-columns: 1fr; gap: 8px; } .sline { width: 1px; height: 14px; margin-left: 24px; } .sline::after { display: none; }
    .srow + .srow { margin-top: 14px; }
  }
  @media (prefers-reduced-motion: reduce) { .rv { opacity: 1; transform: none; transition: none; } .sline::after, .dtop > img { animation: none; } }
"""

PAGE = """<!DOCTYPE html>
<html lang="zh-CN">
<head>
<meta charset="UTF-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>{title}｜蘅桐智算 HENGTONG AI</title>
<meta name="description" content="{lead}">
<meta name="theme-color" content="#0f111f">
<style>{css}</style>
<link rel="stylesheet" href="../css/mobile.css">
</head>
<body>

<div class="dtop">
  <img src="../assets/scenes/{slug}.jpg" alt="">
  <header class="top wrap">
    <a class="brand" href="../index.html" aria-label="蘅桐智算 首页"><b>蘅桐智算</b><i>HENGTONG AI</i></a>
    <nav aria-label="主导航">
      <a href="../index.html#process">服务流程</a>
      <a class="on" href="../index.html#industries">行业方案</a>
      <a href="../index.html#stack">软硬件一体</a>
      <a href="../index.html#standards">交付标准</a>
    </nav>
    <a class="cta-top" href="../index.html#contact">预约咨询</a>
  </header>
  <div class="wrap">
    <section class="dhero">
      <p class="crumb"><a href="../index.html#industries">行业方案</a> · {no} / 06</p>
      <h1>{title}</h1>
      <p class="lead">{lead}</p>
      <div class="cta"><a class="btn primary" href="../index.html#contact">预约咨询</a><a class="btn ghost" href="../index.html#industries">查看全部场景</a></div>
    </section>
    <div class="facts">
      <div><small>典型应用</small><b>{apps}</b></div>
{facts}
    </div>
  </div>
</div>

<main>
  <section class="sec">
    <div class="wrap">
      <div class="shead rv"><h2>落地之前，<span class="nb">通常卡在这里</span></h2></div>
      <div class="cards rv">
{pains}
      </div>
    </div>
  </section>

  <section class="sec">
    <div class="wrap">
      <div class="shead rv"><h2>三个典型应用</h2><p class="wide">{solution}</p></div>
      <div class="stage rv">
{flows}
      </div>
    </div>
  </section>

  <section class="sec">
    <div class="wrap">
      <div class="shead rv"><h2>交付什么，<span class="nb">需要你准备什么</span></h2></div>
      <div class="lists rv">
        <div><h3>我们交付</h3><ol>
{deliver}
        </ol></div>
        <div><h3>需要你准备</h3><ol>
{prepare}
        </ol></div>
      </div>
    </div>
  </section>

  <section class="sec">
    <div class="wrap">
      <div class="shead rv"><h2>分三步落地</h2></div>
      <div class="trio rv" style="margin-top:0">
{steps}
      </div>
    </div>
  </section>

  <section class="sec">
    <div class="wrap">
      <div class="shead rv"><h2>一次落地，<span class="nb">是这样发生的</span></h2><p>以一个典型场景为例，推演从诊断到复用的过程</p></div>
      <div class="story rv">
        <div class="bg"><div class="no">场景推演</div><h3>{who}</h3><p>{before}</p><div class="after"><small>落地之后</small><b>{after}</b></div></div>
        <ol class="tl">
{flow}
        </ol>
        <div class="mets"><small>用这些指标衡量</small>{metrics}</div>
      </div>
      <p class="fine">以上为按行业常见情况所做的推演，用于说明落地过程，不是真实客户案例。</p>
    </div>
  </section>

  <section class="sec">
    <div class="wrap">
      <div class="shead rv"><h2>硬件与部署</h2><p class="wide">{hardware}</p></div>
      <div class="trio kv rv" style="margin-top:0">
{deploy}
      </div>
    </div>
  </section>

  <section class="sec">
    <div class="wrap">
      <a class="next rv" href="{next_slug}.html"><span><small>下一个场景 · {next_no} / 06</small><b>{next_title}</b></span><i>→</i></a>
    </div>
  </section>

  <section class="sec">
    <div class="wrap">
      <div class="shead rv"><h2>聊聊你的业务，<span class="nb">看 AI 落在哪里</span></h2><p>三句话说清需求，一个工作日内有人联系你。</p><div class="cta"><a class="btn primary" href="../index.html#contact">预约咨询</a></div></div>
    </div>
  </section>
</main>

<footer><div class="wrap"><a class="official" href="../assets/wechat.jpg" target="_blank" rel="noopener"><img src="../assets/wechat.jpg" width="86" height="86" alt="蘅桐智算微信公众号二维码"><span><strong>关注微信公众号</strong><small>扫码关注</small></span></a><span>蘅桐智算 HENGTONG AI · 企业级 AI Agent 落地服务商</span><span>© 2026 HENGTONG AI</span></div></footer>

<script>
(function () {{
  var rv = [].slice.call(document.querySelectorAll('.rv'));
  if (/[?&]still/.test(location.search) || !('IntersectionObserver' in window)) {{ rv.forEach(function (e) {{ e.classList.add('in'); }}); return; }}
  var io = new IntersectionObserver(function (es) {{ es.forEach(function (x) {{ if (x.isIntersecting) {{ x.target.classList.add('in'); io.unobserve(x.target); }} }}); }}, {{ threshold: .12 }});
  rv.forEach(function (e) {{ io.observe(e); }});
}})();
</script>
</body>
</html>
"""

FLOW = """        <div class="srow"><div class="snode"><small>输入</small>{inp}</div><i class="sline" style="--d:{d1}s"></i><div class="snode ag"><b>{name}</b>{act}</div><i class="sline" style="--d:{d2}s"></i><div class="snode out"><small>输出</small>{out}</div></div>"""


def main():
    out_dir = ROOT / "scenarios"
    out_dir.mkdir(exist_ok=True)
    e = html.escape
    hues = (190, 225, 262)
    for idx, s in enumerate(SCENARIOS):
        nxt = SCENARIOS[(idx + 1) % len(SCENARIOS)]
        x = EXTRA[s["slug"]]
        st = x["story"]
        steps = "\n".join(f'        <div><small>0{i} · {e(a)}</small><p>{e(b)}</p></div>' for i, (a, b) in enumerate(x["steps"], 1))
        flow = "\n".join(f'          <li><span class="no">{e(a)}</span><p>{e(b)}</p></li>' for a, b in st["flow"])
        metrics = "".join(f"<span>{e(m)}</span>" for m in st["metrics"])
        deliver = "\n".join(f'          <li><i>0{i}</i>{e(t)}</li>' for i, t in enumerate(x["deliver"], 1))
        prepare = "\n".join(f'          <li><i>0{i}</i>{e(t)}</li>' for i, t in enumerate(x["prepare"], 1))
        apps = "、".join(e(c[0]) for c in s["cases"])
        facts = "\n".join(f'      <div><small>{e(a)}</small><b>{e(b)}</b></div>' for a, b in x["deploy"][:2])
        deploy = "\n".join(f'        <div><small>{e(a)}</small><b>{e(b)}</b></div>' for a, b in x["deploy"])
        pains = "\n".join(
            f'        <div class="card" style="--h:{hues[n - 1]}"><div class="no">{n:02d}</div><h3>{e(p)}</h3><p>{e(x["pain_desc"][n - 1])}</p></div>'
            for n, p in enumerate(s["pains"], 1)
        )
        flows = "\n".join(
            FLOW.format(name=e(c[0]), inp=e(c[1]), act=e(c[2]), out=e(c[3]), d1=i * .5, d2=i * .5 + 1.3)
            for i, c in enumerate(s["cases"])
        )
        page = PAGE.format(
            css=CSS, slug=s["slug"], title=e(s["title"]), lead=e(s["lead"]), no=f"{idx + 1:02d}", pains=pains,
            solution=e(s["solution"]), flows=flows, hardware=e(s["hardware"]), steps=steps, flow=flow, deliver=deliver, prepare=prepare, apps=apps, facts=facts, metrics=metrics, deploy=deploy,
            who=e(st["who"]), before=e(st["before"]), after=e(st["after"]),
            next_slug=nxt["slug"], next_no=f"{(idx + 1) % len(SCENARIOS) + 1:02d}", next_title=e(nxt["title"]),
        )
        (out_dir / f'{s["slug"]}.html').write_text(page, encoding="utf-8")
        print("wrote", f'scenarios/{s["slug"]}.html')


if __name__ == "__main__":
    main()
