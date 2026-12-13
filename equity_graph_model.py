# -*- coding: utf-8 -*-
"""
GCC(海湾六国)上市企业 股权穿透 / 实际控制人识别 图模型
=========================================================
数据：约 54 家海湾六国上市企业 + 上游主权基金/政府/家族/控股平台，
      股东持股比例来自公司年报、交易所披露、Marketscreener/Investing.com 等公开来源。

图建模：
  节点 Node  : 上市企业 / 控股平台 / 主权基金 / 政府 / 家族或个人 / 公众(分散)
  有向边 Edge: 股东 -> 被持股公司，属性 pct(持股比例) / concert(一致行动人组)

图算法：
  1. 一致性行动人合并(节点聚合)         aggregate_direct()
  2. 控制权判定(绝对/相对/分散)          resolve_controller()  — 递归+记忆化+环保护
  3. 实际控制人上溯(可达性/反向遍历)     resolve_controller()  沿控制块上溯至根
  4. 穿透持股(多路径枚举 + 边权连乘)      enumerate_paths()     DFS 简单路径
  5. 控制链(最大连乘路径)                chain = max(paths)
  6. 强连通分量(Tarjan) 交叉持股环检测    tarjan_scc()
  7. 控制枢纽中心性(度数/被控公司数)      ranking()

输出：equity_graph_data.json  —— 供交互式 HTML Demo 直接内嵌使用。
"""

import json
from collections import defaultdict

# ============================ 图数据 ============================
NODES = {}
EDGES = []


def N(nid, label, label_en, typ, country, listed=False, ticker="", exchange="", sector="", note=""):
    """typ: government / sovereign_fund / family / person / holding / listed / public"""
    NODES[nid] = dict(id=nid, label=label, labelEn=label_en, type=typ,
                      country=country, listed=listed, ticker=ticker,
                      exchange=exchange, sector=sector, note=note)


def E(src, dst, pct, note="", concert=None, approx=False):
    EDGES.append(dict(source=src, target=dst, pct=float(pct), note=note,
                      concert=concert, approx=approx))


# ---------- 政府(根节点) ----------
N("gov_saudi", "沙特阿拉伯政府", "Government of Saudi Arabia", "government", "沙特")
N("gov_uae", "阿联酋联邦政府", "UAE Federal Government", "government", "阿联酋")
N("gov_abudhabi", "阿布扎比酋长国政府", "Government of Abu Dhabi", "government", "阿联酋")
N("gov_dubai", "迪拜酋长国政府", "Government of Dubai", "government", "阿联酋")
N("gov_sharjah", "沙迦酋长国政府", "Government of Sharjah", "government", "阿联酋")
N("gov_qatar", "卡塔尔政府", "Government of Qatar", "government", "卡塔尔")
N("gov_kuwait", "科威特政府", "Government of Kuwait", "government", "科威特")
N("gov_bahrain", "巴林政府", "Government of Bahrain", "government", "巴林")
N("gov_oman", "阿曼政府/王室", "Government / Royal Court of Oman", "government", "阿曼")

# ---------- 主权基金(政府 100% 持有) ----------
SF = [
    ("pif", "沙特公共投资基金", "Public Investment Fund (PIF)", "沙特", "gov_saudi"),
    ("gosi", "沙特社保基金(GOSI/Hassana)", "GOSI / Hassana Investment", "沙特", "gov_saudi"),
    ("adia", "阿布扎比投资局", "Abu Dhabi Investment Authority (ADIA)", "阿联酋", "gov_abudhabi"),
    ("mubadala", "穆巴达拉投资公司", "Mubadala Investment Company", "阿联酋", "gov_abudhabi"),
    ("adq", "阿布扎比投资局ADQ", "Abu Dhabi Developmental Holding (ADQ)", "阿联酋", "gov_abudhabi"),
    ("adic", "阿布扎比投资委员会", "Abu Dhabi Investment Council", "阿联酋", "gov_abudhabi"),
    ("icd", "迪拜投资公司", "Investment Corporation of Dubai (ICD)", "阿联酋", "gov_dubai"),
    ("dubai_holding", "迪拜控股", "Dubai Holding", "阿联酋", "gov_dubai"),
    ("eia", "阿联酋投资局", "Emirates Investment Authority (EIA)", "阿联酋", "gov_uae"),
    ("qia", "卡塔尔投资局", "Qatar Investment Authority (QIA)", "卡塔尔", "gov_qatar"),
    ("qatar_energy", "卡塔尔能源", "QatarEnergy", "卡塔尔", "gov_qatar"),
    ("grssa", "卡塔尔社保机构", "General Retirement & Social Insurance", "卡塔尔", "gov_qatar"),
    ("kia", "科威特投资局", "Kuwait Investment Authority (KIA)", "科威特", "gov_kuwait"),
    ("pifss", "科威特公共社保机构", "Public Institution for Social Security", "科威特", "gov_kuwait"),
    ("mumtalakat", "巴林Mumtalakat主权基金", "Bahrain Mumtalakat Holding", "巴林", "gov_bahrain"),
    ("bahrain_sio", "巴林社保机构", "Social Insurance Organization (Bahrain)", "巴林", "gov_bahrain"),
    ("oia", "阿曼投资局", "Oman Investment Authority (OIA)", "阿曼", "gov_oman"),
    ("oman_inv_fund", "阿曼投资基金", "Oman Investment Fund", "阿曼", "gov_oman"),
    ("oman_social", "阿曼社保基金", "Social Protection Fund (Oman)", "阿曼", "gov_oman"),
    ("royal_court", "阿曼王室事务局", "Royal Court Affairs (Oman)", "阿曼", "gov_oman"),
]
for nid, label, en, country, gov in SF:
    N(nid, label, en, "sovereign_fund", country)
    E(gov, nid, 100, "政府全资持有主权基金")

# ---------- 家族 / 个人(根节点) ----------
FAM = [
    ("fam_alrajhi", "Al Rajhi 家族", "Al Rajhi Family", "沙特"),
    ("fam_alkabeer", "Al Kabeer 亲王(Sultan Holding)", "Prince Sultan bin Mohammed Al Kabeer", "沙特"),
    ("fam_alagil", "Al-Agil 家族", "Al-Agil Family / Jarir Commercial Inv.", "沙特"),
    ("fam_almohaidib", "Al Muhaidib / Al Rabea 家族财团", "Al Muhaidib / Al Rabea Families", "沙特"),
    ("prince_alwaleed", "Alwaleed bin Talal 王子", "Prince Alwaleed bin Talal", "沙特"),
    ("fam_alshaya", "Alshaya 家族", "Alshaya Family", "科威特"),
    ("person_alabbar", "Mohamed Alabbar", "Mohamed Alabbar", "阿联酋"),
    ("person_fancy", "Samir Fancy", "Samir Jimmy Fancy", "阿曼"),
    ("person_zainal", "Abdulhameed Zainal", "Abdulhameed Zainal", "巴林"),
    ("person_bahwan", "Suhail Bahwan", "Suhail Al Mukhaini Bahwan", "阿曼"),
]
for nid, label, en, country in FAM:
    N(nid, label, en, "family", country)

# ---------- 控股平台 / 中间实体 ----------
HOLD = [
    ("aramco_chem", "Aramco Chemical(沙特阿美子公司)", "Aramco Chemical Company", "沙特"),
    ("salic", "SALIC(沙特农业投资公司)", "Saudi Agricultural & Livestock Investment Co.", "沙特"),
    ("sultan_holding", "Sultan Holding Group", "Sultan Holding Group", "沙特"),
    ("jarir_inv", "Jarir Commercial Investments", "Jarir Commercial Investments Co.", "沙特"),
    ("assila", "Assila Investments", "Assila Investment Company", "沙特"),
    ("almohaidib_sons", "Abdulkadir Al Muhaidib & Sons", "Abdulkadir Al Muhaidib & Sons", "沙特"),
    ("alrabea_partners", "Mohammed AlRabea & Partners", "Mohammed Abdullah AlRabea & Partners", "沙特"),
    ("kingdom_holding", "Kingdom Holding Company", "Kingdom Holding Company", "沙特"),
    ("abdul latif", "Abdul Latif Jameel", "Abdul Latif Jameel", "沙特"),
    ("vision_invest", "Vision Invest", "Vision Invest", "沙特"),
    ("xrg", "XRG(ADNOC全资子公司)", "XRG (ADNOC subsidiary)", "阿联酋"),
    ("ad_power", "Abu Dhabi Power Corporation (ADQ子公司)", "Abu Dhabi Power Corporation", "阿联酋"),
    ("eii c", "Emirates Int'l Investment Co.", "Emirates International Investment Co.", "阿联酋"),
    ("dh7", "DH 7 LLC (Dubai Holding)", "DH 7 LLC", "阿联酋"),
    ("dh8", "DH 8 LLC (Dubai Holding)", "DH 8 LLC", "阿联酋"),
    ("ihc", "International Holding Company", "International Holding Company (IHC)", "阿联酋"),
    ("alshaya_united", "Alshaya United Co.", "Alshaya United Company", "科威特"),
    ("nig", "National Industries Group", "National Industries Group (Holding)", "科威特"),
    ("oztel", "Oztel Holdings(Omantel子公司)", "Oztel Holdings", "阿曼"),
    ("cbq", "卡塔尔商业银行", "Commercial Bank of Qatar", "卡塔尔"),
    ("qatar_holding", "Qatar Holding(QIA子公司)", "Qatar Holding LLC", "卡塔尔"),
    ("qatari_diar", "Qatari Diar(QIA子公司)", "Qatari Diar Real Estate", "卡塔尔"),
    ("tawoos", "Tawoos LLC", "Tawoos LLC", "阿曼"),
    ("al_dawriya", "Al-Dawriya Services LLC", "Al-Dawriya Services LLC", "阿曼"),
    ("omnivest", "Omnivest Group", "Omnivest Group", "阿曼"),
    ("fincorp", "Fincorp W.L.L.", "Fincorp W.L.L.", "巴林"),
    ("amber", "Amber Holding Limited", "Amber Holding Limited", "巴林"),
    ("sharjah_asset", "Sharjah Asset Management", "Sharjah Asset Management Holding", "阿联酋"),
    ("sharjah_pension", "Sharjah Social Security Fund", "Sharjah Social Security Fund", "阿联酋"),
]
# 修正含空格的 id
HOLD_FIX = [
    ("kingdom_holding", "Kingdom Holding Company", "Kingdom Holding Company", "沙特"),
    ("alfajr", "Abdul Latif Jameel", "Abdul Latif Jameel", "沙特"),
    ("eiic", "Emirates Int'l Investment Co.", "Emirates International Investment Co.", "阿联酋"),
]
HOLD = [h for h in HOLD if h[0] not in ("abdul latif", "eii c", "kingdom_holding")] + HOLD_FIX
for nid, label, en, country in HOLD:
    N(nid, label, en, "holding", country)

# ---------- 公众股东(分散,不参与控制判定) ----------
N("public", "公众/其他投资者(分散)", "Public & Other Investors (widely held)", "public", "—")

# ---------- 上市企业(54 家) ----------
# (id, 中文名, 英文名, 国家, 交易所, 代码, 行业)
LISTED = [
    # 沙特 (19)
    ("aramco", "沙特阿美", "Saudi Aramco", "沙特", "Tadawul", "2222.SR", "能源"),
    ("sabic", "沙特基础工业公司", "SABIC", "沙特", "Tadawul", "2010.SR", "化工"),
    ("alrajhi", "拉吉哈银行", "Al Rajhi Bank", "沙特", "Tadawul", "1120.SR", "银行"),
    ("snb", "沙特国民银行", "Saudi National Bank", "沙特", "Tadawul", "1180.SR", "银行"),
    ("stc", "沙特电信公司", "stc Group", "沙特", "Tadawul", "7010.SR", "电信"),
    ("riyad_bank", "利雅得银行", "Riyad Bank", "沙特", "Tadawul", "1010.SR", "银行"),
    ("almarai", "阿尔马拉伊(沙特乳业)", "Almarai Company", "沙特", "Tadawul", "2280.SR", "食品饮料"),
    ("savola", "萨沃拉集团", "Savola Group", "沙特", "Tadawul", "2050.SR", "食品零售"),
    ("mobily", "莫比利电信", "Mobily (Etihad Etisalat)", "沙特", "Tadawul", "7020.SR", "电信"),
    ("zain_ksa", "沙特赞电信", "Zain KSA", "沙特", "Tadawul", "7030.SR", "电信"),
    ("jarir", "吉尔书店", "Jarir Marketing", "沙特", "Tadawul", "4193.SR", "零售"),
    ("sec", "沙特电力公司", "Saudi Electricity Company", "沙特", "Tadawul", "1060.SR", "公用事业"),
    ("yansab", "延布国家石化", "Yanbu National Petrochemical", "沙特", "Tadawul", "2290.SR", "化工"),
    ("maaden", "沙特矿业(马登)", "Saudi Arabian Mining (Ma'aden)", "沙特", "Tadawul", "1211.SR", "矿业"),
    ("acwa", "ACWA 电力", "ACWA Power", "沙特", "Tadawul", "2341.SR", "电力水务"),
    ("alinma", "阿尔因玛银行", "Alinma Bank", "沙特", "Tadawul", "1150.SR", "银行"),
    ("tadawul", "沙特交易所集团", "Saudi Tadawul Group", "沙特", "Tadawul", "1111.SR", "金融基建"),
    ("bsf", "沙特法国银行", "Banque Saudi Fransi", "沙特", "Tadawul", "1050.SR", "银行"),
    ("saib", "沙特投资银行", "The Saudi Investment Bank", "沙特", "Tadawul", "1030.SR", "银行"),
    # 阿联酋 (17)
    ("fab", "阿布扎比第一银行", "First Abu Dhabi Bank", "阿联酋", "ADX", "FAB", "银行"),
    ("emirates_nbd", "阿联酋国民银行", "Emirates NBD", "阿联酋", "DFM", "EMIRATESNBD", "银行"),
    ("adcb", "阿布扎比商业银行", "Abu Dhabi Commercial Bank", "阿联酋", "ADX", "ADCB", "银行"),
    ("eand", "阿联酋电信集团(e&)", "Emirates Telecom (e&)", "阿联酋", "ADX", "EAND", "电信"),
    ("emaar", "伊玛尔地产", "Emaar Properties", "阿联酋", "DFM", "EMAAR", "房地产"),
    ("dib", "迪拜伊斯兰银行", "Dubai Islamic Bank", "阿联酋", "DFM", "DIB", "银行"),
    ("taqa", "阿布扎比国家能源", "TAQA", "阿联酋", "ADX", "TAQA", "能源"),
    ("adnoc_gas", "ADNOC 天然气", "ADNOC Gas", "阿联酋", "ADX", "ADNOCGAS", "油气"),
    ("adnoc_ls", "ADNOC 物流与服务", "ADNOC Logistics & Services", "阿联酋", "ADX", "ADNOCLS", "航运物流"),
    ("adnoc_drill", "ADNOC 钻井", "ADNOC Drilling", "阿联酋", "ADX", "ADNOCDRILL", "油服"),
    ("adnoc_dist", "ADNOC 分销", "ADNOC Distribution", "阿联酋", "ADX", "ADNOCDIST", "成品油"),
    ("dewa", "迪拜水电局", "DEWA", "阿联酋", "DFM", "DEWA", "公用事业"),
    ("aldar", "阿尔达地产", "Aldar Properties", "阿联酋", "ADX", "ALDAR", "房地产"),
    ("adib", "阿布扎比伊斯兰银行", "Abu Dhabi Islamic Bank", "阿联酋", "ADX", "ADIB", "银行"),
    ("du", "迪拜综合电信(du)", "Emirates Integrated Telecom (du)", "阿联酋", "DFM", "DU", "电信"),
    ("sib", "沙迦伊斯兰银行", "Sharjah Islamic Bank", "阿联酋", "ADX", "SIB", "银行"),
    ("adnh", "阿布扎比国家酒店", "Abu Dhabi National Hotels", "阿联酋", "ADX", "ADNH", "酒店旅游"),
    # 卡塔尔 (6)
    ("qnb", "卡塔尔国民银行", "Qatar National Bank", "卡塔尔", "QSE", "QNBK", "银行"),
    ("ooredoo", "奥瑞都电信", "Ooredoo", "卡塔尔", "QSE", "ORDS", "电信"),
    ("industries_qatar", "卡塔尔工业公司", "Industries Qatar", "卡塔尔", "QSE", "IQCD", "石化工业"),
    ("qewc", "卡塔尔电力水务", "Qatar Electricity & Water", "卡塔尔", "QSE", "QEWS", "电力水务"),
    ("barwa", "巴尔瓦地产", "Barwa Real Estate", "卡塔尔", "QSE", "BRES", "房地产"),
    ("nakilat", "卡塔尔天然气运输", "Qatar Gas Transport (Nakilat)", "卡塔尔", "QSE", "QGTS", "航运"),
    # 科威特 (5)
    ("nbk", "科威特国民银行", "National Bank of Kuwait", "科威特", "Boursa Kuwait", "NBK", "银行"),
    ("kfh", "科威特金融中心", "Kuwait Finance House", "科威特", "Boursa Kuwait", "KFH", "伊斯兰银行"),
    ("zain_group", "Zain 集团", "Zain Group", "科威特", "Boursa Kuwait", "ZAIN", "电信"),
    ("mabanee", "马巴尼地产", "Mabanee Company", "科威特", "Boursa Kuwait", "MABANEE", "房地产"),
    ("boubyan", "布比延银行", "Boubyan Bank", "科威特", "Boursa Kuwait", "BOUBYAN", "伊斯兰银行"),
    # 巴林 (3)
    ("batelco", "巴林电信", "Batelco", "巴林", "Bahrain Bourse", "BATELCO", "电信"),
    ("bbk", "巴林科威特银行", "Bank of Bahrain and Kuwait", "巴林", "Bahrain Bourse", "BBK", "银行"),
    ("bnh", "巴林国民控股", "Bahrain National Holding", "巴林", "Bahrain Bourse", "BNH", "保险"),
    # 阿曼 (4)
    ("bank_muscat", "阿曼国民银行", "Bank Muscat", "阿曼", "MSX", "BKMB", "银行"),
    ("omantel", "阿曼电信", "Omantel", "阿曼", "MSX", "OTEL", "电信"),
    ("nbo", "阿曼国家银行", "National Bank of Oman", "阿曼", "MSX", "NBOB", "银行"),
    ("renaissance", "文艺复兴服务公司", "Renaissance Services", "阿曼", "MSX", "RNSS", "综合服务"),
]
for nid, cn, en, country, exch, ticker, sector in LISTED:
    N(nid, cn, en, "listed", country, listed=True, ticker=ticker, exchange=exch, sector=sector)

# ---------- 控股平台的上游(使控制链可上溯) ----------
E("fam_alkabeer", "sultan_holding", 100, "亲王全资持有")
E("fam_alagil", "jarir_inv", 100, "家族控股")
E("prince_alwaleed", "kingdom_holding", 100, "王子控股")
E("fam_alshaya", "alshaya_united", 100, "家族控股")
E("gov_saudi", "salic", 60, "PIF/SALIC 归属沙特国家资本", concert="沙特国家资本")
E("pif", "salic", 40, "PIF 控股", concert="沙特国家资本")
E("aramco", "aramco_chem", 100, "全资子公司")
E("gov_abudhabi", "xrg", 100, "ADNOC 国有")
E("gov_abudhabi", "ad_power", 100, "ADQ 旗下")
E("gov_abudhabi", "ihc", 100, "阿布扎比王室相关")
E("dubai_holding", "dh7", 100, "全资子公司", concert="迪拜政府系")
E("dubai_holding", "dh8", 100, "全资子公司", concert="迪拜政府系")
E("gov_dubai", "dubai_holding", 100, "迪拜政府全资")
E("gov_qatar", "qatar_holding", 100, "QIA 全资子公司")
E("gov_qatar", "qatari_diar", 100, "QIA 全资子公司")
E("oia", "oman_inv_fund", 100, "OIA 下属")
E("omantel", "oztel", 100, "全资投资平台")
E("gov_oman", "royal_court", 100, "王室机构")
E("gov_qatar", "cbq", 28.0, "卡塔尔机构持股(股权分散)", approx=True)
E("person_fancy", "tawoos", 100, "创办人持有")
E("fam_alshaya", "nig", 20, "家族参股", approx=True)

# ============================ 上市企业股权边(图谱边=持股证据) ============================
# —— 沙特 ——
E("gov_saudi", "aramco", 81.48, "政府直接持股(2024年报)")
E("pif", "aramco", 16.0, "含Sanabil及PIF全资实体", approx=True)
E("aramco_chem", "sabic", 70.0, "沙特阿美子公司控股")
E("fam_alrajhi", "alrajhi", 12.5, "家族持股(董事会多数)", approx=True)
E("pif", "snb", 37.24, "单一最大股东")
E("pif", "stc", 64.0, "PIF 控股", approx=True)
E("pif", "riyad_bank", 21.8, "第一大股东", concert="沙特国家资本")
E("gosi", "riyad_bank", 10.39, "Hassana(GOSI)", concert="沙特国家资本")
E("fam_almohaidib", "riyad_bank", 8.74, "Al Sharbatly 家族", approx=True)
E("sultan_holding", "almarai", 23.7, "第一大股东")
E("salic", "almarai", 16.32, "SALIC 持股", concert="沙特国家资本")
E("almohaidib_sons", "almarai", 5.19, "创始人股东")
E("assila", "savola", 13.53, "第一大股东", approx=True)
E("alrabea_partners", "savola", 11.24, "主要股东")
E("almohaidib_sons", "savola", 9.85, "主要股东")
E("eand", "mobily", 27.99, "阿联酋e&控股(跨境)")
E("zain_group", "zain_ksa", 37.05, "科威特Zain集团控股(跨境)")
E("jarir_inv", "jarir", 21.83, "Al-Agil家族控股")
E("pif", "sec", 74.3, "PIF 控股")
E("aramco", "sec", 6.9, "沙特阿美持股")
E("sabic", "yansab", 51.0, "SABIC 绝对控股")
E("pif", "maaden", 65.2, "PIF 控股", approx=True)
E("pif", "acwa", 44.16, "PIF 第一大股东", concert="沙特国家资本")
E("vision_invest", "acwa", 22.75, "Vision Invest", concert="沙特国家资本")
E("pif", "alinma", 10.0, "成立时持股")
E("pif", "tadawul", 60.0, "PIF 控股")
E("kingdom_holding", "bsf", 16.38, "Alwaleed王子为第一大股东")
E("gosi", "saib", 25.61, "Hassana/GOSI 控股")

# —— 阿联酋 ——
E("mubadala", "fab", 37.9, "第一大股东")
E("gov_abudhabi", "fab", 17.7, "阿布扎比王室成员", concert="阿布扎比政府系")
E("icd", "emirates_nbd", 40.9, "第一大股东", concert="迪拜政府系")
E("dh7", "emirates_nbd", 14.8, "Dubai Holding", concert="迪拜政府系")
E("mubadala", "adcb", 60.8, "绝对控股")
E("gov_uae", "eand", 60.0, "联邦政府控股(经EIA)", concert="阿联酋联邦")
E("eia", "eand", 0.0, "EIA 持股(并入联邦口径)", concert="阿联酋联邦")
E("icd", "emaar", 22.27, "第一大股东", concert="迪拜政府系")
E("dh7", "emaar", 7.45, "Dubai Holding", concert="迪拜政府系")
E("icd", "dib", 27.97, "第一大股东")
E("ad_power", "taqa", 90.03, "ADQ旗下绝对控股")
E("xrg", "adnoc_dist", 77.0, "ADNOC全资子公司控股")
E("gov_abudhabi", "adnoc_gas", 86.0, "ADNOC 国有控股")
E("taqa", "adnoc_gas", 5.0, "TAQA 参股")
E("gov_abudhabi", "adnoc_ls", 78.0, "ADNOC 控股")
E("gov_abudhabi", "adnoc_drill", 78.5, "ADNOC 控股", approx=True)
E("gov_dubai", "dewa", 82.0, "迪拜政府控股")
E("mubadala", "aldar", 28.03, "第一大股东", concert="阿布扎比政府系")
E("ihc", "aldar", 26.52, "IHC/Alpha Dhabi", concert="阿布扎比政府系")
E("eiic", "adib", 39.4, "阿布扎比投资财团")
E("emirates_nbd", "adib", 6.78, "Emirates NBD 参股")
E("eia", "du", 50.1, "联邦投资局控股")
E("dh8", "du", 19.7, "Dubai Holding", concert="迪拜政府系")
E("gov_sharjah", "sib", 55.0, "沙迦政府及相关机构", approx=True)
E("sharjah_asset", "sib", 28.46, "Sharjah Asset Mgmt", approx=True)
E("adic", "adnh", 17.5, "第一大股东")
E("eiic", "adnh", 9.79, "参股")

# —— 卡塔尔 ——
E("qia", "qnb", 50.0, "QIA 控股")
E("qia", "ooredoo", 53.28, "QIA 绝对控股")
E("grssa", "ooredoo", 12.73, "卡塔尔社保", approx=True)
E("adia", "ooredoo", 5.0, "ADIA 参股(跨境)", approx=True)
E("qatar_energy", "industries_qatar", 51.0, "QatarEnergy 控股")
E("grssa", "industries_qatar", 15.0, "社保机构", approx=True)
E("qatar_holding", "qewc", 28.09, "QIA子公司")
E("grssa", "qewc", 14.3, "社保机构")
E("qatar_energy", "qewc", 10.74, "QatarEnergy")
E("qatari_diar", "barwa", 45.0, "QIA旗下Qatari Diar")
E("qatar_energy", "nakilat", 36.3, "QatarEnergy 控股", approx=True)

# —— 科威特 ——
E("pifss", "nbk", 6.17, "最大单一股东(股权分散)")
E("kia", "kfh", 15.0, "KIA 第一大股东", approx=True)
E("pifss", "kfh", 9.0, "社保机构", approx=True)
E("gov_kuwait", "kfh", 7.0, "政府直接", approx=True)
E("oztel", "zain_group", 21.9, "Omantel旗下Oztel(跨境)")
E("kia", "zain_group", 15.9, "KIA 第二大股东")
E("pifss", "zain_group", 5.5, "社保机构")
E("alshaya_united", "mabanee", 34.17, "Alshaya家族控股")
E("nig", "mabanee", 17.81, "National Industries Group")
E("nbk", "boubyan", 60.41, "NBK 绝对控股")

# —— 巴林 ——
E("mumtalakat", "batelco", 36.67, "主权基金控股")
E("amber", "batelco", 20.0, "Amber Holding")
E("bahrain_sio", "batelco", 20.0, "社保机构", approx=True)
E("fincorp", "bbk", 26.19, "第一大股东")
E("bahrain_sio", "bbk", 19.27, "社保机构")
E("kia", "bbk", 19.2, "KIA(跨境)")
E("person_zainal", "bnh", 7.22, "个人大股东")
E("public", "bnh", 86.0, "公众分散持有", approx=True)

# —— 阿曼 ——
E("royal_court", "bank_muscat", 27.31, "王室事务局控股")
E("oman_social", "bank_muscat", 19.64, "养老金信托")
E("omnivest", "bank_muscat", 15.0, "Omnivest", approx=True)
E("oman_inv_fund", "omantel", 51.0, "政府投资基金控股")
E("oia", "omantel", 5.99, "OIA 持股")
E("cbq", "nbo", 34.9, "卡塔尔商业银行控股(跨境)")
E("person_bahwan", "nbo", 14.75, "Bahwan 家族")
E("oman_social", "nbo", 9.99, "社保基金")
E("tawoos", "renaissance", 11.58, "创办人控股平台")
E("person_fancy", "renaissance", 10.04, "董事长个人")
E("oman_social", "renaissance", 6.9, "社保基金")

# 给「上市企业」补足公众流通股(用于完整持股结构展示，不参与控制判定)
listed_ids = {x[0] for x in LISTED}
share_sum = defaultdict(float)
for e in EDGES:
    if e["target"] in listed_ids:
        share_sum[e["target"]] += e["pct"]
for cid in listed_ids:
    if share_sum[cid] < 99.5:
        E("public", cid, round(100 - share_sum[cid], 2), "公众流通股(分散)")

# ============================ 英文显示映射（供全英文 Demo 使用） ============================
COUNTRY_EN = {"沙特": "Saudi Arabia", "阿联酋": "UAE", "卡塔尔": "Qatar",
              "科威特": "Kuwait", "巴林": "Bahrain", "阿曼": "Oman", "—": "Global"}
SECTOR_EN = {
    "能源": "Energy", "化工": "Chemicals", "银行": "Banking", "电信": "Telecom",
    "食品饮料": "Food & Beverage", "零售": "Retail", "公用事业": "Utilities",
    "矿业": "Mining", "电力水务": "Power & Water", "金融基建": "Financial Infrastructure",
    "房地产": "Real Estate", "油气": "Oil & Gas", "航运物流": "Shipping & Logistics",
    "航运": "Shipping", "伊斯兰银行": "Islamic Banking", "油服": "Oilfield Services",
    "成品油": "Fuel Retail", "酒店旅游": "Hospitality", "保险": "Insurance",
    "综合服务": "Diversified Services", "石化工业": "Petrochemicals", "食品零售": "Food & Retail",
}
TYPE_EN = {"government": "Government", "sovereign_fund": "Sovereign Fund",
           "family": "Family", "person": "Individual", "holding": "Holding Co.",
           "listed": "Listed Company", "public": "Public Float"}
CONTROL_EN = {
    "绝对控股": "Absolute Control", "相对控股": "Relative Control",
    "一致行动人控股": "Concert Party Control",
    "股权分散(无实控人)": "Widely Held (No Controller)",
    "交叉持股环": "Cross-holding Loop", "公众分散持股": "Publicly Held", "—": "—",
}
CONCERT_EN = {"迪拜政府系": "Dubai Government Bloc", "沙特国家资本": "Saudi State Capital",
              "阿布扎比政府系": "Abu Dhabi Government Bloc", "阿联酋联邦": "UAE Federal Bloc"}

# ============================ 图算法 ============================
out = defaultdict(list)   # 股东 -> 被持股
inn = defaultdict(list)   # 被持股 -> 股东
for e in EDGES:
    out[e["source"]].append(e)
    inn[e["target"]].append(e)

ROOT_TYPES = {"government", "family", "person", "public"}


def direct_blocks(node):
    """一致行动人合并：把同一 concert 组 / 同一股东的直接持股聚合。"""
    blocks = defaultdict(float)
    rep = {}
    members = defaultdict(list)
    for e in inn[node]:
        if NODES[e["source"]]["type"] == "public":
            continue
        key = e["concert"] if e["concert"] else e["source"]
        blocks[key] += e["pct"]
        rep.setdefault(key, e["source"])
        members[key].append(e["source"])
    return blocks, rep, members


_memo = {}


def is_root(nid):
    return NODES[nid]["type"] in ROOT_TYPES or not inn[nid]


def resolve(nid, stack=None):
    """实际控制人上溯 + 控制权判定。返回 dict(controller root + 控制类型 + 链)"""
    if stack is None:
        stack = set()
    if nid in _memo:
        return _memo[nid]
    if nid in stack:                      # 环保护
        return dict(root=nid, label=NODES[nid]["label"], type=NODES[nid]["type"],
                    controlType="交叉持股环", blockPct=0, via=nid, cycle=True)
    if is_root(nid):
        res = dict(root=nid, label=NODES[nid]["label"], type=NODES[nid]["type"],
                   controlType="—", blockPct=100.0, via=nid, cycle=False)
        _memo[nid] = res
        return res

    stack.add(nid)
    blocks, rep, members = direct_blocks(nid)
    if not blocks:
        res = dict(root=nid, label=NODES[nid]["label"], type=NODES[nid]["type"],
                   controlType="公众分散持股", blockPct=0, via=nid, cycle=False)
    else:
        ranked = sorted(blocks.items(), key=lambda kv: -kv[1])
        top_key, top_pct = ranked[0][0], ranked[0][1]
        second = ranked[1][1] if len(ranked) > 1 else 0.0
        if top_pct > 50:
            ctl = "绝对控股"
        elif top_pct >= 15 and top_pct >= 1.25 * second:
            ctl = "相对控股"
        elif len(members[top_key]) > 1 and top_pct >= 20:
            ctl = "一致行动人控股"
        else:
            ctl = "股权分散(无实控人)"
        parent = resolve(rep[top_key], stack)
        res = dict(root=parent["root"],
                   label=NODES[parent["root"]]["label"],
                   type=parent["type"],
                   controlType=ctl,
                   blockPct=round(top_pct, 2),
                   via=rep[top_key],
                   concertMembers=members[top_key] if len(members[top_key]) > 1 else [],
                   cycle=parent.get("cycle", False))
    stack.discard(nid)
    _memo[nid] = res
    return res


def enumerate_paths(src, dst, max_depth=8, limit=40):
    """穿透持股：枚举 src->dst 的所有简单路径，记录边权连乘(穿透比例)。"""
    results = []

    def dfs(node, visited, pct, edges_path):
        if len(results) >= limit:
            return
        if node == dst:
            results.append(dict(nodes=visited[:], pct=round(pct, 3),
                                hops=[round(x, 2) for x in edges_path]))
            return
        if len(visited) > max_depth:
            return
        for e in out[node]:
            nx = e["target"]
            if nx in visited:
                continue
            visited.append(nx)
            edges_path.append(e["pct"])
            dfs(nx, visited, pct * e["pct"] / 100.0, edges_path)
            edges_path.pop()
            visited.pop()

    dfs(src, [src], 100.0, [])
    results.sort(key=lambda r: -r["pct"])
    return results


def tarjan_scc():
    """Tarjan 强连通分量：检测交叉持股环。"""
    index = 0
    idx = {}
    low = {}
    stack = []
    on = set()
    sccs = []

    def strong(v):
        nonlocal index
        idx[v] = low[v] = index
        index += 1
        stack.append(v)
        on.add(v)
        for e in out[v]:
            w = e["target"]
            if w not in idx:
                strong(w)
                low[v] = min(low[v], low[w])
            elif w in on:
                low[v] = min(low[v], idx[w])
        if low[v] == idx[v]:
            comp = []
            while True:
                w = stack.pop()
                on.discard(w)
                comp.append(w)
                if w == v:
                    break
            if len(comp) > 1:
                sccs.append(comp)

    for n in NODES:
        if n not in idx:
            strong(n)
    return sccs


def build_analysis():
    result = {}
    for cid, cn, en, country, exch, ticker, sector in LISTED:
        ctrl = resolve(cid)
        root = ctrl["root"]
        # 穿透持股：从实际控制人到该公司
        if root == cid:
            paths = [dict(nodes=[cid], pct=100.0, hops=[])]
            look = 100.0
        else:
            paths = enumerate_paths(root, cid)
            look = round(sum(p["pct"] for p in paths), 2) if paths else 0.0
        chain = paths[0] if paths else dict(nodes=[root, cid], pct=0, hops=[])
        direct = sorted(
            [dict(id=e["source"], label=NODES[e["source"]]["label"],
                  labelEn=NODES[e["source"]]["labelEn"], pct=e["pct"],
                  type=NODES[e["source"]]["type"], country=NODES[e["source"]]["country"],
                  countryEn=COUNTRY_EN.get(NODES[e["source"]]["country"], NODES[e["source"]]["country"]),
                  concert=e["concert"],
                  concertEn=CONCERT_EN.get(e["concert"], e["concert"]) if e["concert"] else "",
                  approx=e["approx"])
             for e in inn[cid] if e["source"] != "public"],
            key=lambda d: -d["pct"])
        # 祖先集合(可达上游规模)
        seen = set()
        q = [cid]
        while q:
            x = q.pop()
            for e in inn[x]:
                s = e["source"]
                if s not in seen:
                    seen.add(s)
                    q.append(s)
        cross = any(NODES[e["source"]]["country"] not in ("—", country)
                    for e in inn[cid])
        result[cid] = dict(
            id=cid, label=cn, labelEn=en, country=country, exchange=exch,
            ticker=ticker, sector=sector,
            countryEn=COUNTRY_EN.get(country, country),
            sectorEn=SECTOR_EN.get(sector, sector),
            controller=root, controllerLabel=NODES[root]["label"],
            controllerLabelEn=NODES[root]["labelEn"],
            controllerType=NODES[root]["type"],
            controllerTypeEn=TYPE_EN.get(NODES[root]["type"], NODES[root]["type"]),
            controllerCountry=NODES[root]["country"],
            controllerCountryEn=COUNTRY_EN.get(NODES[root]["country"], NODES[root]["country"]),
            controlType=ctrl["controlType"],
            controlTypeEn=CONTROL_EN.get(ctrl["controlType"], ctrl["controlType"]),
            blockPct=ctrl["blockPct"],
            lookthrough=look, chain=chain, paths=paths[:12],
            direct=direct, upstreamCount=len(seen), crossBorder=cross,
            concertMembers=ctrl.get("concertMembers", []))
    return result


def main():
    analysis = build_analysis()
    sccs = tarjan_scc()

    # 控制枢纽排名：每个实际控制人控股的上市公司数
    hub = defaultdict(list)
    for cid, a in analysis.items():
        hub[a["controller"]].append(cid)
    ranking = []
    for root, comps in hub.items():
        ranking.append(dict(id=root, label=NODES[root]["label"],
                            labelEn=NODES[root]["labelEn"],
                            type=NODES[root]["type"],
                            typeEn=TYPE_EN.get(NODES[root]["type"], NODES[root]["type"]),
                            country=NODES[root]["country"],
                            countryEn=COUNTRY_EN.get(NODES[root]["country"], NODES[root]["country"]),
                            count=len(comps), companies=comps))
    ranking.sort(key=lambda r: -r["count"])

    countries = defaultdict(int)
    for cid, cn, en, country, *_ in LISTED:
        countries[country] += 1

    cross_edges = [e for e in EDGES
                   if e["source"] in NODES and e["target"] in NODES
                   and NODES[e["source"]]["country"] not in ("—",)
                   and NODES[e["target"]]["type"] == "listed"
                   and NODES[e["source"]]["country"] != NODES[e["target"]]["country"]]

    nodes_out = []
    for n in NODES.values():
        m = dict(n)
        m["countryEn"] = COUNTRY_EN.get(n["country"], n["country"])
        m["typeEn"] = TYPE_EN.get(n["type"], n["type"])
        nodes_out.append(m)

    data = dict(
        nodes=nodes_out,
        edges=EDGES,
        analysis=analysis,
        ranking=ranking,
        sccs=sccs,
        stats=dict(
            nListed=len(LISTED),
            nNodes=len(NODES),
            nEdges=len(EDGES),
            nCountries=len(countries),
            countryCount=dict(countries),
            nControllers=len(hub),
            nCrossBorder=len(cross_edges),
            nCycles=len(sccs),
        ),
    )

    out_path = "equity_graph_data.json"
    with open(out_path, "w", encoding="utf-8") as f:
        json.dump(data, f, ensure_ascii=False, separators=(",", ":"))

    # ---------- 控制台摘要 ----------
    print("=" * 78)
    print("GCC 上市企业股权穿透图模型 —— 算法运行结果")
    print("=" * 78)
    print(f"上市企业 {data['stats']['nListed']} 家 | 图节点 {data['stats']['nNodes']} | "
          f"持股边 {data['stats']['nEdges']} | 跨境持股 {data['stats']['nCrossBorder']} 条 | "
          f"交叉持股环 {data['stats']['nCycles']} 个")
    print(f"识别实际控制人 {data['stats']['nControllers']} 个")
    print("-" * 78)
    print("【控制枢纽 Top 12】(按控股上市公司数量)")
    for r in ranking[:12]:
        print(f"  {r['label']:<28} {r['type']:<16} 控股 {r['count']:>2} 家")
    print("-" * 78)
    print("【穿透链条抽样】")
    for cid in ["yansab", "mobily", "zain_ksa", "boubyan", "nbo", "fab", "emaar", "aldar"]:
        a = analysis[cid]
        chain = " → ".join(NODES[n]["label"] for n in a["chain"]["nodes"])
        print(f"  {a['label']:<16} 实控人={a['controllerLabel']:<18} "
              f"类型={a['controlType']:<16} 穿透={a['lookthrough']:>6.2f}%")
        print(f"      链: {chain}")
    print("-" * 78)
    print(f"已导出 {out_path}")
    return data


if __name__ == "__main__":
    main()
