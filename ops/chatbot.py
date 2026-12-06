"""GIP 고객 상담 챗봇 자동 응답 v1 (2026-12-06) — 기존 #customer-desk(csd-js)에 정책 자동 답변층을 넣고 자동 안내를 켠다. 여러 번 실행해도 결과가 같다."""
import json, re

RSV = "https://chochanwoo7114-dot.github.io/gip-reserve/"
POL = [
    ["환불", "환불 안내: 지금은 결제 창구 개통 준비 중이라 결제 없이 사전 예약만 받고 있습니다. 결제가 열리면 상품별 환불 규정을 결제 화면에 먼저 알려 드립니다. 전자책은 내려받은 뒤에는 환불되지 않습니다. 개별 사정은 [문의 남기기]에 남겨 주세요."],
    ["해지|취소|탈퇴", "예약 취소 안내: 사전 예약은 결제가 없어 비용이 들지 않습니다. [문의 남기기]에 '예약 취소'와 성함·이메일을 남겨 주시면 예약 정보를 지워 드립니다."],
    ["결제|카드|계좌|입금|구매", "결제 안내: 결제 창구는 개통 준비 중입니다. 지금은 사전 예약 센터(" + RSV + ")에서 결제 없이 예약하실 수 있고, 예약하신 분께 개통 소식을 가장 먼저 알려 드립니다."],
    ["할인|쿠폰|이벤트", "할인 안내: 사전 예약 독자께는 예약 할인(10%)을 드립니다. 사전 예약 센터: " + RSV],
    ["종목|매수|매도|수익률|추천주|투자상담|사도돼|살까|팔까|사야|팔아야|오를까|떨어질까", "개별 종목 추천이나 매매 상담은 하지 않습니다. 모든 내용은 정보 제공·교육 목적이며 투자 권유가 아닙니다."],
    ["지원금|정책자금|보조금|바우처", "GIP는 정부 기관이 아니며 지원 선정을 보장하지 않습니다. 성공보수는 받지 않습니다. 신청 전에 공고 원문을 꼭 확인해 주세요. 더 궁금하신 점은 [문의 남기기]로 남겨 주세요."],
    ["언제답|답변시간|운영시간|몇시", "자동 안내는 24시간 바로 답해 드립니다. 사람 답변이 필요한 문의는 [문의 남기기]로 접수하시면 순서대로 이메일로 답해 드립니다."],
]
QA = [["가격은 어떻게 정해지나요?", "페이지에 표시된 가격은 기준가입니다. 범위·기간을 상담에서 문서로 정한 뒤 확정하며, 확정 전에는 비용이 생기지 않습니다.", "가격 비용 요금 얼마 견적"]]
CHIPS = ["가격은 어떻게 정해지나요?", "결제·환불은 어떻게 되나요?", "사람과 상담하고 싶어요"]
OLD = "if(/사람|상담원|직원|담당자|민원|불만|환불|해지/.test(Q))"
NEW = ("/*gip-bot-pol*/var P=C.pol||[];for(var pi=0;pi<P.length;pi++){if(new RegExp(P[pi][0]).test(Q))return P[pi][1];}"
       "if(/사람|상담원|직원|담당자|민원|불만/.test(Q))")
CFG = re.compile(r'(<script id="csd-cfg">window\.__CSD__=)(\{.*?\})(;</script>)', re.S)


def apply_bot(s):
    if 'id="csd-cfg"' not in s or OLD not in s and "/*gip-bot-pol*/" not in s:
        return s, False
    o = s
    s = s.replace(OLD, NEW, 1)
    m = CFG.search(s)
    if m:
        c = json.loads(m.group(2))
        c["noBot"] = False
        c["pol"] = POL
        qa = c.get("qa") or []
        have = {q[0] for q in qa}
        c["qa"] = qa + [q for q in QA if q[0] not in have]
        c.setdefault("chips", CHIPS)
        s = s[:m.start()] + m.group(1) + json.dumps(c, ensure_ascii=False).replace("</", "<\\/") + m.group(3) + s[m.end():]
    if 'id="gip-bot-css"' not in s and '</head>' in s:
        s = s.replace('</head>', '<style id="gip-bot-css">.csd-fab{z-index:950!important}.csd{z-index:960!important}</style></head>', 1)
    return s, s != o


if __name__ == "__main__":
    import sys
    for p in sys.argv[1:]:
        t = open(p, encoding="utf-8").read()
        n, ch = apply_bot(t)
        if ch:
            open(p, "w", encoding="utf-8").write(n)
        print(("변경 " if ch else "유지 ") + p)
