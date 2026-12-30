#!/usr/bin/env python3
"""전문 분야 페이지(site/services/*.html)를 만든다. 내용은 이 파일의 PAGES에서 고친다.
사용: python3 build_services.py  (저장소 루트에서)
"""
import json, os, re
from build_checkups import head, FOOT, CTA, BASE, SITE, e

DISC = ("이 페이지는 일반적인 세무 정보 안내입니다. 실제 세금과 특례 적용 여부는 개인별 사실관계와 신고 시점의 법령에 따라 "
        "달라지므로, 신고 전에 반드시 개별 검토를 받으시기 바랍니다.")

CSS = """<style>
.sv-lead{font-size:17px;color:var(--muted);line-height:1.8;margin:0 0 8px}
.sv-card{background:#fff;border:1px solid var(--line);border-radius:10px;padding:24px 26px;margin:18px 0}
.sv-card h2{font-size:19px;color:var(--navy);margin:0 0 12px}
.sv-card ul,.sv-card ol{margin:0;padding-left:20px;line-height:1.85}
.sv-card li{margin:2px 0}
.sv-card p{margin:0 0 8px;line-height:1.8}
.sv-card .law{font-size:13.5px;color:var(--muted)}
.sv-table{width:100%;border-collapse:collapse;font-size:15px}
.sv-table th,.sv-table td{border-top:1px solid var(--line);padding:10px 8px;text-align:left;vertical-align:top;line-height:1.6}
.sv-table th{color:var(--navy);width:34%;font-weight:600}
.sv-links{list-style:none;padding:0!important;margin:0}
.sv-links li{padding:7px 0;border-top:1px dashed var(--line)}
.sv-links li:first-child{border-top:0}
.sv-links a{color:var(--ink);text-decoration:none;font-weight:600}
.sv-links a:hover{color:var(--yellow)}
.sv-faq h3{font-size:16px;color:var(--ink);margin:16px 0 6px}
.sv-faq h3:first-of-type{margin-top:0}
.sv-other{font-size:15px;color:var(--muted);margin-top:22px}
.sv-other a{color:var(--navy);font-weight:600;margin-right:12px}
</style>"""

VIDEOS = {"capital-gains-tax": [["smal7_tgKIU", "연말 부동산 양도, 올해 두 번 팔면 양도세 늘어날까?"], ["Ct2OdC4kZYY", "상생임대 12월 31일 마감, 양도세 감면 기한 정리"], ["IBK0k3zup8Y", "장특공제 개편, 2029년부터 '오래 산 집'만 공제"], ["MAFkcQz2fFE", "다주택자 양도세 중과, 2027년엔 줄어들까? 정부안 정리"]], "inheritance-gift-tax": [["udxpH9hcYK0", "자녀에게 돈 줄 때 증여세 0원? 10년 합산·재차증여 주의"], ["ENY01bJcdbs", "같은 10억, 아파트 vs 예금 상속세 차이? 금융재산 상속공제"], ["DUKETOXIrBE", "재건축 입주권 증여, 언제 줘야 덜 낼까? 취득세 3.5% vs 12%"], ["wD0aMA4CPz4", "주식 증여 후 주가 떨어졌다면? 신고기한 안에 취소·재증여"], ["5e3C1JwgeYE", "부모님 집 판 돈 2억, 증여 말고 빌리면? 차용증·상속 채권"]], "bookkeeping": [["hzZ7CE655nY", "세무기장, 어떤 분들께 필요할까요?"], ["B13qDsxO7Yc", "12월 31일 지나면 못 줄여요! 개인사업자 연말 절세 체크"], ["f-DfwCej0XM", "미용실 세금, 장부 없이 경비율 신고해도 될까?"], ["yWUev8oj_wk", "음식점 의제매입세액공제 9/109, 2028년까지 연장"], ["-OyAuJrhE2c", "접대비 한도, 우리 회사는 얼마까지?"]], "tax-refund-claim": [["B13qDsxO7Yc", "12월 31일 지나면 못 줄여요! 개인사업자 연말 절세 체크"], ["2-U6x24EHjE", "연말정산 미리보기, 12월 31일 전에 환급액 늘리려면?"], ["ztgX_dYNuAA", "월세 세액공제 한도 1,400만 원, 이번 연말정산부터?"], ["wD0aMA4CPz4", "주식 증여 후 주가 떨어졌다면? 신고기한 안에 취소·재증여"]]}
CHANNEL = "https://www.youtube.com/@%EB%8B%A4%EC%86%A1%EC%84%B8%EB%AC%B4%ED%9A%8C%EA%B3%84"

PAGES = [
 {
  "slug": "capital-gains-tax",
  "updated": "2026-12-30",
  "short": "양도소득세",
  "title": "송파·문정 양도소득세 상담 | 다송세무회계 송원근 세무사",
  "h1": "양도소득세, 팔기 전에 먼저 계산해 보세요",
  "desc": "송파구 문정동 다송세무회계 송원근 세무사의 양도소득세 상담. 1세대 1주택·일시적 2주택 비과세, 다주택 중과, 장기보유특별공제, 입주권·분양권, 예정신고까지 직접 검토합니다.",
  "lead": "주택·토지·상가를 팔 때 내는 양도소득세는 같은 금액에 팔아도 보유·거주 기간, 주택 수, 취득 시점의 지역에 따라 세금이 크게 달라집니다. 다송세무회계 송원근 세무사가 계약 전 검토부터 예정신고까지 직접 맡습니다.",
  "who": [
    "집을 한 채 팔면서 1세대 1주택 비과세가 되는지 확인하고 싶은 분",
    "새 집을 먼저 사서 일시적으로 2주택이 된 분",
    "조정대상지역에 2주택 이상을 가지고 있어 중과 여부가 걱정되는 분",
    "재건축·재개발 조합원입주권이나 분양권을 팔거나, 대체주택을 가진 분",
    "상속받은 집·토지, 가족에게 싸게 산 부동산을 파는 분",
    "토지거래허가구역·비사업용 토지를 파는 분",
  ],
  "check": [
    "<b>1세대 1주택 비과세</b>: 2년 보유(취득 당시 조정대상지역이면 2년 거주 포함), 양도가액 12억원 초과분 과세 계산",
    "<b>일시적 2주택 특례</b>: 기존 집 취득 1년 뒤 새 집 취득, 새 집 취득일부터 3년 안에 기존 집 양도. 2026년 8월 4일 이후 조정대상지역 안에서 조정대상지역 새 집을 산 경우는 2년",
    "<b>다주택 중과</b>: 조정대상지역 2주택 +20%p, 3주택 이상 +30%p. 다만 시행령으로 정하는 주택은 2027년 양도분 +5%p·+10%p, 2028년 양도분 +10%p·+15%p로 한시 완화. 장기보유특별공제는 완화 기간에도 배제. 중과 제외 주택 해당 여부도 확인",
    "<b>장기보유특별공제</b>: 보유 3년 이상부터 적용. 2027년 양도분까지는 1세대 1주택 보유·거주기간별 최대 80%. 주택은 2028년부터 거주기간 중심의 '장기거주 소득공제'로 바뀌고, 공제 한도(2028년 20억원, 2029년부터 10억원)가 생김",
    "<b>기본공제</b>: 연 250만원. 2027년 양도분부터 10년 이상 거주하고 양도가액 30억원 이하인 1세대 1주택은 연 2,500만원(특수관계인에게 양도하면 제외)",
    "<b>필요경비</b>: 취득세, 중개수수료, 확장·샷시 같은 자본적 지출 등 빠뜨리기 쉬운 비용과 증빙",
    "<b>입주권·분양권, 대체주택, 상속주택 특례</b>와 부담부증여 시 양도세·증여세 함께 계산",
  ],
  "law": "근거: 소득세법 제89조·제95조·제103조·제104조·제105조(2026.12.22. 개정 포함), 같은 법 시행령 제154조·제155조·제160조",
  "deadlines": [
    ("예정신고", "양도일이 속하는 달의 말일부터 2개월 안 (부담부증여의 채무 부분은 3개월)"),
    ("확정신고", "같은 해에 여러 건을 양도한 경우 등, 다음 해 5월 1일~31일"),
    ("토지거래허가구역 토지", "허가 전에 대금을 다 받은 경우 허가일이 속하는 달의 말일부터 2개월"),
  ],
  "deadline_law": "근거: 소득세법 제105조·제110조",
  "docs": ["매매계약서(취득·양도 모두)", "취득세 영수증, 중개수수료 영수증", "공사비·샷시·확장 등 자본적 지출 증빙", "세대원 주민등록등본·초본(주소 이력)", "다른 주택·입주권·분양권 보유 내역"],
  "related": [("/yangdo", "양도소득세 계산기"), ("/checkups/2026-11-19-cgt-expenses", "집·땅 팔 때 쓴 공사비·중개수수료, 양도세 신고에서 빠지지 않았나요?"),
              ("/checkups/2026-11-20-low-price-family-purchase", "가족에게 시세보다 싸게 산 부동산을 팔았나요?"),
              ("/checkups/2026-12-08-family-corp-property-market-value", "가족법인과 부동산을 사고팔았는데 시세 기준 추징 통지를 받으셨나요?"),
              ("/checkups/2026-12-04-incorporation-carryover-late-filing", "법인전환 후 양도세 신고를 놓쳐 이월과세가 배제된다는 안내를 받으셨나요?")],
  "faq": [
    ("집을 팔기 전에 상담해야 하나요, 판 뒤에 해도 되나요?", "비과세·중과 여부는 잔금일과 보유·거주 기간, 다른 주택의 취득·처분 순서로 정해집니다. 계약 전에 검토하면 잔금일 조정 등으로 선택할 수 있는 방법이 남아 있는 경우가 많아, 가능하면 계약 전에 상담하시는 것이 좋습니다."),
    ("일시적 2주택은 몇 년 안에 팔아야 하나요?", "원칙은 새 집 취득일부터 3년입니다. 다만 2026년 10월 1일부터 시행된 개정으로, 조정대상지역에 기존 집이 있는 상태에서 2026년 8월 4일 이후 조정대상지역 새 집을 취득한 경우는 2년 안에 팔아야 합니다. 2026년 8월 3일 이전에 계약금을 낸 경우는 종전 규정이 적용됩니다."),
    ("양도세 신고는 언제까지 해야 하나요?", "부동산은 양도일(보통 잔금일)이 속하는 달의 말일부터 2개월 안에 예정신고를 해야 합니다. 비과세 대상이라도 12억원 초과 고가주택은 신고 대상이 됩니다."),
  ],
 },
 {
  "slug": "inheritance-gift-tax",
  "updated": "2026-12-30",
  "short": "상속세·증여세",
  "title": "송파 상속세·증여세 세무사 | 문정동 다송세무회계 송원근 세무사",
  "h1": "상속세·증여세, 재산을 넘기기 전에 순서를 정하세요",
  "desc": "송파구 문정동 다송세무회계 송원근 세무사의 상속세·증여세 상담. 상속재산 평가, 배우자·일괄공제, 10년 합산, 자녀·배우자 증여, 혼인·출산공제, 부담부증여, 입주권 증여를 직접 검토합니다.",
  "lead": "상속세와 증여세는 재산을 언제, 누구에게, 어떤 순서로 넘기느냐에 따라 세금이 달라지고, 평가 방법과 공제 요건을 놓치면 되돌리기 어렵습니다. 송파·문정 지역 아파트처럼 거래가 많은 부동산은 공시가격이 아니라 시가로 평가되는 경우가 많아 평가 단계부터 꼼꼼히 봐야 합니다. 송파구 문정동 다송세무회계 송원근 세무사가 재산 평가부터 신고까지 직접 맡습니다.",
  "who": [
    "부모님이 돌아가셔서 상속세 신고 대상인지부터 확인해야 하는 분",
    "송파·강남권 아파트를 상속받아 시가 평가와 세액이 걱정되는 분",
    "부모님을 모시고 한집에 살다가 그 집을 상속받는 분(동거주택 상속공제 검토)",
    "상속재산을 가족끼리 어떻게 나눌지 세금과 함께 정하려는 분",
    "자녀·배우자에게 현금, 아파트, 토지 지분을 증여하려는 분",
    "재건축 조합원입주권을 자녀에게 증여하려는 분(증여세와 취득세, 조합원 지위 양도 제한 함께 검토)",
    "결혼·출산을 앞둔 자녀에게 자금을 지원하려는 부모님",
    "증여한 재산을 되돌리려 하거나, 이미 낸 세금을 다시 확인하고 싶은 분",
  ],
  "check": [
    "<b>재산 평가</b>: 시가(매매사례가액·감정가액) 원칙과 기준시가 적용 가능 여부, 감정평가 필요성",
    "<b>상속공제</b>: 일괄공제 5억원과 기초·인적공제 비교, 배우자 상속공제(최소 5억원, 최대 30억원)와 분할 기한, 금융재산·동거주택 공제",
    "<b>사전증여 합산</b>: 상속개시 전 증여재산 가산, 증여는 같은 사람(부모는 부부 합산)에게 10년 안에 받은 재산 합산",
    "<b>증여재산공제</b>: 배우자 6억원, 부모→성년 자녀 5천만원(미성년 2천만원), 혼인·출산 증여 1억원 추가",
    "<b>부담부증여</b>: 채무 부분 양도소득세와 증여세를 함께 계산해 유불리 비교",
    "<b>아파트 평가</b>: 상속개시일 전후 6개월 안에 그 아파트의 매매·감정가가 있으면 그 가액, 없으면 면적·위치·용도·기준시가가 같거나 비슷한 다른 아파트의 거래가를 시가로 볼 수 있음",
    "<b>동거주택 상속공제</b>: 10년 이상 한집에서 동거하고 1세대 1주택 등 요건을 갖추면 주택가액(채무 차감) 전액, 최대 6억원 공제",
    "<b>납부 방법</b>: 납부세액 2천만원 초과 시 담보를 제공하고 최대 10년 연부연납(일반 상속재산), 물납 요건, 신고세액공제 3%",
  ],
  "law": "근거: 상속세 및 증여세법 제19조·제21조·제22조·제23조의2·제47조·제53조·제53조의2·제60조·제69조·제71조, 같은 법 시행령 제49조",
  "deadlines": [
    ("상속세 신고", "상속개시일(사망일)이 속하는 달의 말일부터 6개월 안 (피상속인이나 상속인이 외국에 주소를 둔 경우 9개월)"),
    ("증여세 신고", "증여받은 날이 속하는 달의 말일부터 3개월 안"),
    ("배우자 상속재산 분할", "상속세 신고기한 다음 날부터 9개월이 되는 날까지 분할·등기"),
  ],
  "deadline_law": "근거: 상속세 및 증여세법 제19조·제67조·제68조",
  "docs": ["가족관계증명서, 제적등본(상속)", "부동산 등기부등본, 예금·주식 잔고증명", "최근 10년간 가족 간 증여·이체 내역", "부채 증빙(대출·임대보증금·장례비)", "증여 대상 재산의 매매·감정가 자료"],
  "related": [("/gift", "증여세 계산기"), ("/checkups/2026-11-19-gift-return", "증여한 부동산·주식을 되돌리고 싶다면?"),
              ("/checkups/2026-11-24-inheritance-installment-interest", "상속세 연부연납 가산금도 다시 계산됐는지 확인해 보세요"),
              ("/checkups/2026-11-23-family-business-gift-5yr-aftercare", "가업승계 증여세 특례 후 5년이 지나 추징세를 내셨나요?")],
  "faq": [
    ("상속세는 재산이 얼마부터 내나요?", "상속세는 상속재산에서 공제를 뺀 금액에 매깁니다. 일괄공제 5억원이 기본이고 배우자가 있으면 배우자 상속공제가 최소 5억원 더해져, 배우자와 자녀가 함께 상속받는 경우 통상 10억원 안팎까지는 세금이 나오지 않는 경우가 많습니다. 다만 사전증여 합산, 재산 평가액, 채무에 따라 달라지므로 재산 목록으로 개별 계산해야 합니다."),
    ("자녀에게 세금 없이 증여할 수 있는 금액은 얼마인가요?", "부모가 성년 자녀에게 증여하는 경우 10년간 5천만원(미성년 자녀는 2천만원)까지 공제됩니다. 자녀가 혼인신고일 전후 2년 안이나 출생일·입양신고일부터 2년 안에 받는 증여는 1억원이 추가로 공제됩니다. 부와 모에게 받은 금액은 합산합니다."),
    ("증여세 신고를 꼭 해야 하나요?", "공제 범위 안이라 낼 세금이 없어도 신고해 두면 나중에 자금출처나 취득가액을 증명하는 근거가 됩니다. 기한 안에 신고하면 납부세액의 3%를 신고세액공제로 받을 수 있습니다."),
    ("송파 아파트를 상속받으면 얼마로 평가하나요?", "원칙은 시가입니다. 상속개시일 전후 6개월 안에 그 아파트의 매매·감정·수용·경매 가액이 있으면 그 가액을, 없으면 면적·위치·용도·기준시가가 같거나 비슷한 다른 아파트의 거래가액을 시가로 볼 수 있습니다. 거래가 많은 송파·문정 아파트는 공시가격보다 높게 평가되는 경우가 많아, 감정평가를 받을지 신고 전에 비교해 보는 것이 좋습니다."),
    ("부모님을 모시고 살던 집도 상속세가 나오나요?", "피상속인과 자녀 등 상속인이 상속개시일부터 거슬러 10년 이상 한 주택에서 동거하고, 그 기간 1세대 1주택이었으며, 무주택이거나 피상속인과 공동으로 1세대 1주택을 보유한 동거 상속인이 그 집을 상속받으면 동거주택 상속공제로 주택가액(담보 채무 차감) 전액, 최대 6억원을 공제받을 수 있습니다."),
    ("상속세를 한꺼번에 낼 돈이 없으면 어떻게 하나요?", "상속세 납부세액이 2천만원을 넘으면 담보를 제공하고 연부연납을 신청할 수 있습니다. 일반 상속재산은 허가일부터 10년 범위에서 나눠 낼 수 있고, 각 회 분할 세액은 1천만원을 넘어야 합니다. 나눠 내는 기간에는 가산금이 붙습니다."),
  ],
 },
 {
  "slug": "bookkeeping",
  "short": "개인·법인 세무기장",
  "title": "송파·문정 세무기장(개인사업자·법인) | 다송세무회계 송원근 세무사",
  "h1": "개인사업자·법인 세무기장, 세무사가 직접 봅니다",
  "desc": "송파구 문정동 다송세무회계 송원근 세무사의 개인사업자·법인 세무기장. 부가가치세·종합소득세·법인세 신고, 원천세·4대보험, 성실신고확인, 경정청구, 법인전환을 직접 맡습니다.",
  "lead": "매달 장부와 신고는 놓치지 않는 것만큼 받을 수 있는 공제·감면을 빠뜨리지 않는 것이 중요합니다. 다송세무회계는 송원근 세무사가 거래처 장부를 직접 확인하고, 신고 전 공제·감면 누락 여부까지 함께 검토합니다.",
  "who": [
    "사업자등록을 막 했거나, 매출이 늘어 복식부기·성실신고 대상이 된 개인사업자",
    "병의원, 부동산 매매법인, 광고대행업, 제조업, 통신판매업, 음식점·도소매·미용실 등",
    "세무대리인을 바꾸려는 사업자(기존 장부·자료 인계 포함)",
    "지난 신고에서 고용·투자 세액공제나 감면을 놓친 것 같은 사업자(경정청구)",
    "개인사업자에서 법인으로 전환을 검토하는 분(포괄양수도·현물출자)",
  ],
  "check": [
    "<b>장부와 신고</b>: 부가가치세, 종합소득세(성실신고확인 포함), 법인세 세무조정, 원천세와 4대보험 신고",
    "<b>공제·감면</b>: 통합고용세액공제, 통합투자세액공제, 창업중소기업 감면 등 중복 적용 가능 여부와 사후관리",
    "<b>업종별 쟁점</b>: 병의원 과세·면세 겸업 매입세액 안분, 부동산 매매법인 취득세·양도 시기, 업무용 승용차 비용",
    "<b id=\"claim\">경정청구</b>: 법정신고기한이 지난 뒤 5년 안에, 공제·감면 누락으로 많이 낸 세금을 바로잡아 달라고 청구 (<a href=\"/services/tax-refund-claim\">경정청구 안내 보기</a>)",
    "<b>법인전환</b>: 포괄양수도·현물출자 방식별 세금 비교, 양도소득세 이월과세 요건과 신고 절차",
  ],
  "law": "근거: 부가가치세법 제49조, 소득세법 제70조·제70조의2, 법인세법 제60조, 국세기본법 제45조의2, 조세특례제한법 제32조",
  "deadlines": [
    ("부가가치세 확정신고", "1기(1~6월) 7월 25일까지, 2기(7~12월) 다음 해 1월 25일까지"),
    ("종합소득세", "다음 해 5월 31일까지 (성실신고확인 대상은 6월 30일까지)"),
    ("법인세", "사업연도 종료일이 속하는 달의 말일부터 3개월 안 (12월 결산 법인은 3월 31일)"),
    ("원천세", "지급한 달의 다음 달 10일까지 (반기별 납부 승인 사업자는 7월·1월 10일)"),
  ],
  "deadline_law": "근거: 부가가치세법 제49조, 소득세법 제70조·제70조의2·제128조, 법인세법 제60조",
  "docs": ["사업자등록증, 대표자 신분 확인", "홈택스 수임 동의(전자세금계산서·카드 매출 자료 조회)", "사업용 계좌·카드 내역", "직원 인적사항과 급여 내역", "직전 신고서와 장부(대리인 변경 시)"],
  "related": [("/checkups/2026-12-02-startup-relief-employment-credit", "창업감면을 받는 해에 고용세액공제도 받으셨나요?"),
              ("/checkups/2026-11-30-investment-credit-2024-temporary", "2024년 기계·설비 투자세액공제를 12%로 받으셨나요?"),
              ("/checkups/2026-12-03-sincere-filer-medical-education-credit", "성실신고확인 사업자, 의료비·교육비·월세 세액공제도 받으셨나요?"),
              ("/checkups/2026-12-09-clinic-common-input-vat", "병의원 부가세 매입세액, 덜 공제받지 않았나요?"),
              ("/checkups/2026-12-07-vehicle-depreciation-claim", "사업용 승용차 감가상각비를 장부에 넣지 않으셨나요?")],
  "faq": [
    ("세무대리인을 바꾸면 기존 장부는 어떻게 하나요?", "홈택스 수임 동의를 새로 받고, 기존 대리인에게 받은 장부·신고서를 이어받아 기장합니다. 연도 중간에 바꾸더라도 그해 결산은 연속되도록 맞춥니다."),
    ("지난 신고에서 빠진 공제도 돌려받을 수 있나요?", "법정신고기한이 지난 뒤 5년 안이라면 경정청구로 바로잡아 달라고 청구할 수 있습니다. 고용·투자 세액공제, 창업감면처럼 요건이 복잡한 항목에서 누락이 생기기 쉬워, 최근 5년 신고서를 함께 검토합니다."),
    ("개인사업자는 언제 법인전환을 검토하나요?", "소득세율 구간, 사업용 부동산 유무, 가업승계 계획에 따라 달라집니다. 사업용 부동산이 있으면 양도소득세 이월과세와 취득세를 함께 따져야 하고, 이월과세는 신고 절차를 놓치면 적용되지 않을 수 있어 전환 전에 일정을 함께 정합니다."),
  ],
 },
 {
  "slug": "tax-refund-claim",
  "short": "경정청구(세금 환급)",
  "title": "송파·문정 경정청구·세금 환급 검토 | 다송세무회계 송원근 세무사",
  "h1": "이미 낸 세금, 5년 안이면 다시 볼 수 있습니다",
  "desc": "송파구 문정동 다송세무회계 송원근 세무사의 경정청구 검토. 고용·투자 세액공제, 창업감면, 양도세 필요경비, 증여세·상속세, 취득세·재산세까지 최근 5년 신고에서 빠진 공제·감면을 찾아 청구합니다.",
  "lead": "경정청구는 이미 신고·납부한 세금이 세법에 비해 많이 계산된 경우, 법정신고기한이 지난 뒤 5년 안에 세무서에 바로잡아 달라고 청구하는 절차입니다. 다송세무회계는 송원근 세무사가 최근 5년 신고서를 직접 보고 빠진 공제·감면이 있는지 검토합니다.",
  "who": [
    "직원을 늘렸는데 통합고용세액공제를 받지 않았거나 청년 인원을 빠뜨린 사업자",
    "기계·설비를 샀는데 투자세액공제를 적게 받은 중소기업·개인사업자",
    "창업감면을 받는 기간에 다른 세액공제를 같이 받지 못한 사업자",
    "양도세 신고 때 공사비·중개수수료 같은 필요경비를 빠뜨린 분",
    "증여·상속 후 재산가액이 줄었거나 세금 계산이 달라질 사정이 생긴 분",
    "종합부동산세 고지서를 받았는데 1세대 1주택·합산배제 요건을 다시 보고 싶은 분",
  ],
  "check": [
    "<b>청구 기간</b>: 법정신고기한이 지난 뒤 5년 안. 세무서의 결정·경정으로 늘어난 세금은 처분을 안 날부터 3개월 안",
    "<b>후발적 사유</b>: 판결·심판 결정으로 거래가 다르게 확정된 경우 등은 그 사실을 안 날부터 3개월 안",
    "<b>누가 할 수 있나</b>: 기한 안에 신고한 분, 기한 후 신고한 분, 연말정산을 받은 근로자, 종부세를 고지받은 분",
    "<b>세액공제·감면</b>: 통합고용·통합투자 세액공제, 창업중소기업 감면, 중복 적용 가능 여부와 사후관리 위반 여부",
    "<b>지방세</b>: 취득세·재산세 등은 지방세기본법에 따라 5년 안(결정·경정 후에는 안 날부터 90일 안)",
    "<b>처리 기간</b>: 세무서는 청구일부터 2개월 안에 결과를 통지하고, 통지가 없으면 그 뒤 이의신청·심판청구로 이어갈 수 있음",
  ],
  "law": "근거: 국세기본법 제45조의2, 지방세기본법 제50조",
  "deadlines": [
    ("일반 경정청구", "법정신고기한이 지난 뒤 5년 안"),
    ("세무서 결정·경정으로 늘어난 세금", "처분을 안 날(통지받은 날)부터 3개월 안, 5년 범위 안에서"),
    ("판결 등 후발적 사유", "사유가 생긴 것을 안 날부터 3개월 안"),
    ("세무서 처리", "청구받은 날부터 2개월 안에 결과 통지"),
  ],
  "deadline_law": "근거: 국세기본법 제45조의2, 지방세기본법 제50조",
  "docs": ["최근 5년 신고서(부가세·종소세·법인세·양도세 등)", "홈택스 수임 동의", "직원 명부와 4대보험 취득·상실 내역(고용 공제)", "설비 구입 계약서·세금계산서(투자 공제)", "양도 관련 영수증·계약서(필요경비)"],
  "related": [],
  "all_checkups": True,
  "faq": [
    ("경정청구를 하면 세무조사를 받게 되나요?", "경정청구 자체가 세무조사 대상이 되는 사유는 아닙니다. 다만 세무서가 청구 내용을 확인하려고 증빙을 요청하는 경우가 많아, 청구 전에 증빙을 갖춰 두는 것이 중요합니다."),
    ("5년이 지났으면 방법이 없나요?", "일반 경정청구는 법정신고기한이 지난 뒤 5년까지입니다. 다만 판결로 거래 내용이 다르게 확정된 경우처럼 후발적 사유가 있으면 그 사실을 안 날부터 3개월 안에 청구할 수 있어, 사안별로 확인이 필요합니다."),
    ("환급은 언제 받나요?", "세무서는 청구를 받은 날부터 2개월 안에 결과를 알려야 합니다. 받아들여지면 환급금에 환급가산금이 붙어 지급됩니다. 2개월 안에 통지가 없으면 이의신청이나 심판청구로 다툴 수 있습니다."),
  ],
 },
 {
  "section": "industries",
  "slug": "clinic",
  "short": "병의원 세무",
  "title": "송파·문정 병의원 세무 상담 | 다송세무회계 송원근 세무사",
  "h1": "병의원 세무, 개원 준비부터 매달 장부까지",
  "desc": "송파구 문정동 다송세무회계 송원근 세무사의 병의원 세무 상담. 개원 시 사업자등록·장비 매입, 진료(면세)·미용 시술(과세) 겸업 부가세, 사업장현황신고, 성실신고확인, 공동개원, 직원 4대보험·고용세액공제를 검토합니다.",
  "lead": "의원·치과·한의원은 진료 대부분이 부가가치세 면세지만, 미용 목적 시술은 과세라서 한 병원 안에서 면세와 과세가 섞이는 경우가 많습니다. 수입금액이 커 성실신고확인 대상이 되기 쉽고, 장비·인테리어 투자와 직원 인건비도 큽니다. 다송세무회계는 송원근 세무사가 개원 준비 단계부터 매달 장부와 신고까지 직접 봅니다.",
  "who": [
    "개원을 준비하며 사업자등록, 인테리어·의료장비 매입 정리를 앞둔 원장님",
    "피부·성형·치과처럼 비급여 미용 시술이 있어 부가세 신고가 필요한 병의원",
    "수입금액이 늘어 성실신고확인 대상(보건업 연 5억 원 이상)이 되었거나 가까워진 병의원",
    "두 명 이상이 함께 개원했거나 동업 지분을 정리하려는 원장님",
    "세무대리인을 바꾸거나, 지난 신고에서 빠진 공제가 있는지 확인하고 싶은 병의원",
  ],
  "check": [
    "<b>면세·과세 구분</b>: 진료는 면세, 쌍꺼풀·코성형 등 미용 성형과 여드름·제모·탈모·피부미백 등 미용 시술은 과세. 과세 매출이 있으면 부가세 신고",
    "<b>매입세액 안분</b>: 장비·인테리어·임차료처럼 면세와 과세에 함께 쓰는 매입은 공급가액 비율로 나눠 과세 부분만 공제",
    "<b>사업장현황신고</b>: 면세 수입금액을 다음 해 2월 10일까지 신고(부가세를 신고한 과세 부분은 신고한 것으로 봄)",
    "<b>성실신고확인</b>: 보건업은 수입금액 5억 원 이상이면 대상. 의료비·교육비·월세 세액공제와 확인비용 세액공제까지 함께 검토",
    "<b>개원 투자</b>: 의료장비·인테리어 감가상각, 통합투자세액공제 적용 여부, 창업 감면은 업종 요건부터 확인",
    "<b>인건비</b>: 직원 4대보험·원천세, 통합고용세액공제 상시근로자 계산",
    "<b>공동개원</b>: 동업계약서의 손익분배 비율과 공동사업장 신고, 출자금·차입금 이자 처리",
  ],
  "law": "근거: 부가가치세법 제26조·제40조, 같은 법 시행령 제35조, 소득세법 제70조의2·제78조, 같은 법 시행령 제133조",
  "deadlines": [
    ("사업장현황신고(면세 수입)", "다음 해 2월 10일까지"),
    ("부가가치세 확정신고(과세 매출이 있을 때)", "1기 7월 25일, 2기 다음 해 1월 25일까지"),
    ("종합소득세", "다음 해 5월 31일까지 (성실신고확인 대상은 6월 30일까지)"),
    ("원천세", "지급한 달의 다음 달 10일까지"),
  ],
  "deadline_law": "근거: 소득세법 제70조·제70조의2·제78조, 부가가치세법 제49조",
  "docs": ["사업자등록증, 의료기관 개설신고증", "인테리어·의료장비 계약서와 세금계산서", "진료과목별(급여·비급여, 과세 시술) 매출 자료", "직원 명부와 급여 내역", "공동개원이면 동업계약서"],
  "related": [("/checkups/2026-12-09-clinic-common-input-vat", "미용 시술과 보험 진료를 함께 하는 병의원, 부가세 매입세액을 덜 공제받지 않았나요?"),
              ("/checkups/2026-12-03-sincere-filer-medical-education-credit", "성실신고확인을 받는 개인사업자, 병원비·학비·월세 세액공제도 받으셨나요?"),
              ("/checkups/2026-11-30-investment-credit-2024-temporary", "2024년에 기계·설비를 산 중소기업·개인사업자, 투자세액공제를 12%로 받으셨나요?"),
              ("/checkups/2026-12-07-vehicle-depreciation-claim", "사업용 승용차 감가상각비를 장부에 넣지 않으셨나요?"),
              ("/services/tax-refund-claim", "경정청구(세금 환급) 안내")],
  "faq": [
    ("병원 매출은 모두 부가세가 없나요?", "질병 치료를 위한 진료는 부가세가 면제됩니다. 다만 쌍꺼풀·코성형 같은 미용 목적 성형과 여드름·제모·탈모·피부미백 등 건강보험 요양급여 대상이 아닌 미용 시술은 부가세가 과세됩니다. 과세 매출이 있으면 부가세 신고를 해야 합니다."),
    ("면세 병원도 2월에 신고할 것이 있나요?", "부가세가 면제되는 개인 병의원은 1년 동안의 면세 수입금액을 다음 해 2월 10일까지 사업장현황신고로 신고해야 합니다. 과세 매출을 부가세로 신고했다면 그 부분은 사업장현황신고를 한 것으로 봅니다."),
    ("개인 병원을 주식회사로 바꿀 수 있나요?", "의료기관은 의료법에 따라 의사 개인이나 비영리 의료법인 등만 개설할 수 있어, 일반 주식회사로 바꾸는 방식의 법인전환은 할 수 없습니다. 병원 운영 구조를 바꾸려면 의료법 검토가 함께 필요합니다."),
  ],
 },
]


from industries_data import INDUSTRIES
PAGES += INDUSTRIES
IND = [p for p in PAGES if p.get("section") == "industries"]

def page(p):
    sec = p.get("section", "services")
    url = f"{BASE}/{sec}/{p['slug']}"
    sec_name = "업종별 세무" if sec == "industries" else "업무 분야"
    sec_anchor = "/#industries" if sec == "industries" else "/#services"
    who = "".join(f"<li>{w}</li>" for w in p["who"])
    chk = "".join(f"<li>{c}</li>" for c in p["check"])
    dl = "".join(f"<tr><th>{e(a)}</th><td>{e(b)}</td></tr>" for a, b in p["deadlines"])
    docs = "".join(f"<li>{e(d)}</li>" for d in p["docs"])
    related = list(p["related"])
    if p.get("all_checkups"):
        items = json.load(open(os.path.join(SITE, "..", "news.json"), encoding="utf-8")).get("checkups", [])
        related = [(f"/checkups/{i['id']}", i["title"]) for i in sorted(items, key=lambda i: i["date"], reverse=True)]
    rel = "".join(f'<li><a href="{h}">{e(t)}</a></li>' for h, t in related)
    vids = "".join(f'<li><a href="https://www.youtube.com/shorts/{vid}" target="_blank" rel="noopener">{e(t)}</a></li>' for vid, t in VIDEOS.get(p["slug"], []))
    vid_card = (f'<div class="sv-card"><h2>송원근 세무사 1분 세금 영상</h2><ul class="sv-links">{vids}</ul><p class="law" style="margin-top:10px"><a href="{CHANNEL}/shorts" target="_blank" rel="noopener">유튜브 채널 전체 보기</a> · 영상 속 개정안은 국회 통과 전 내용일 수 있습니다.</p></div>' if vids else "")
    faq = "".join(f"<h3>{e(q)}</h3><p>{e(a)}</p>" for q, a in p["faq"])
    others = "".join(f'<a href="/{o.get("section", "services")}/{o["slug"]}">{e(o["short"])}</a>' for o in PAGES if o is not p)
    ld = [
        {"@context": "https://schema.org", "@type": "Service", "name": p["short"] + " 상담·신고", "serviceType": p["short"],
         "description": p["desc"], "url": url, "areaServed": ["서울 송파구", "문정동"],
         "provider": {"@type": "AccountingService", "name": "다송세무회계", "url": BASE + "/", "telephone": "+82-2-2039-0481",
                      "address": {"@type": "PostalAddress", "streetAddress": "법원로 92 파트너스1, 1동 5층 512호",
                                  "addressLocality": "송파구", "addressRegion": "서울특별시", "addressCountry": "KR"},
                      "employee": {"@type": "Person", "name": "송원근", "jobTitle": "세무사"}}},
        {"@context": "https://schema.org", "@type": "FAQPage", "mainEntity": [
            {"@type": "Question", "name": q, "acceptedAnswer": {"@type": "Answer", "text": a}} for q, a in p["faq"]]},
        {"@context": "https://schema.org", "@type": "BreadcrumbList", "itemListElement": [
            {"@type": "ListItem", "position": 1, "name": "다송세무회계", "item": BASE + "/"},
            {"@type": "ListItem", "position": 2, "name": sec_name, "item": BASE + sec_anchor},
            {"@type": "ListItem", "position": 3, "name": p["short"], "item": url}]},
    ]
    extra = CSS + "".join('<script type="application/ld+json">' + json.dumps(x, ensure_ascii=False) + "</script>" for x in ld)
    h = head(p["title"], p["desc"], url, extra).replace('content="article"', 'content="website"')
    return h + f"""<main class="ck-page">
  <div class="wrap" style="max-width:820px">
    <a class="ck-back" href="{sec_anchor}">{sec_name} 전체 보기</a>
    <p class="ck-meta">송파구 문정동 · 다송세무회계 · {e(p['short'])}</p>
    <h1>{e(p['h1'])}</h1>
    <p class="sv-lead">{e(p['lead'])}</p>
    <div class="sv-card"><h2>이런 분이 상담하러 오십니다</h2><ul>{who}</ul></div>
    <div class="sv-card"><h2>송원근 세무사가 직접 검토하는 내용</h2><ul>{chk}</ul><p class="law" style="margin-top:12px">{e(p['law'])}</p></div>
    <div class="sv-card"><h2>신고 기한</h2><table class="sv-table">{dl}</table><p class="law" style="margin-top:10px">{e(p['deadline_law'])}</p></div>
    <div class="sv-card"><h2>상담은 이렇게 진행합니다</h2><ol>
      <li>전화·네이버 예약으로 상담 시간을 정합니다.</li>
      <li>필요한 자료를 카카오톡·이메일·문자로 미리 받아 검토합니다.</li>
      <li>송원근 세무사가 직접 상담하고, 맡기시면 신고까지 진행합니다.</li></ol>
      <h2 style="margin-top:18px">미리 준비하시면 좋은 자료</h2><ul>{docs}</ul></div>
    <div class="sv-card"><h2>관련 계산기·검토 안내</h2><ul class="sv-links">{rel}</ul></div>
    {vid_card}
    <div class="sv-card sv-faq"><h2>자주 묻는 질문</h2>{faq}</div>
    {CTA}
    <p class="sv-other">다른 분야 보기: {others}<a href="https://blog.naver.com/taxkeun" target="_blank" rel="noopener">세무 칼럼(네이버 블로그)</a><a href="{CHANNEL}" target="_blank" rel="noopener">유튜브</a></p>
    <p class="ck-disc">※ {DISC}</p>
  </div>
</main>
""" + FOOT


def sync_industry_nav():
    """업종별 세무 드롭다운·모바일 칩·홈 섹션을 IND 목록으로 맞춤"""
    import glob
    dd = "".join(f'<a href="/industries/{p["slug"]}">{e(p["short"].replace(" 세무", ""))}</a>' for p in IND)
    chips = dd
    files = [os.path.join(SITE, f) for f in ("index.html", "yangdo.html", "gift.html", "property.html", "jongbu.html")]
    for f in files + [os.path.join(SITE, "..", "build_checkups.py")]:
        t = open(f, encoding="utf-8").read()
        t2 = re.sub(r'(<a class="dd-top" data-dd="ind"[^>]*>.*?</a><div class="dd">).*?(<a class="dd-all")', lambda m: m.group(1) + dd + m.group(2), t, flags=re.S)
        t2 = re.sub(r'(<div class="m-dd" data-for="ind" aria-label="업종별 세무">).*?(</div>)', lambda m: m.group(1) + chips + m.group(2), t2, flags=re.S)
        if f.endswith("index.html"):
            items = "".join(f'\n      <div class="svc"><h3><a href="/industries/{p["slug"]}">{e(p["short"].replace(" 세무", ""))}</a></h3><p>{e(p.get("card") or p["desc"].split(". ", 1)[1])} <a class="svc-more" href="/industries/{p["slug"]}">자세히 보기 →</a></p></div>' for p in IND)
            t2 = re.sub(r'(<section class="services industries" id="industries".*?<div class="svc-list">).*?(\n    </div>\n  </div>\n</section>)', lambda m: m.group(1) + items + m.group(2), t2, flags=re.S)
        if t2 != t:
            open(f, "w", encoding="utf-8").write(t2)


def main():
    sync_industry_nav()
    for p in PAGES:
        sec = p.get("section", "services")
        os.makedirs(os.path.join(SITE, sec), exist_ok=True)
        open(os.path.join(SITE, sec, p["slug"] + ".html"), "w", encoding="utf-8").write(page(p))
    sm = os.path.join(SITE, "sitemap.xml")
    t = open(sm, encoding="utf-8").read()
    t = re.sub(r"\s*<url><loc>https://dasongtax.co.kr/(services|industries)/[^<]*</loc>.*?</url>", "", t)
    add = "".join(f"  <url><loc>{BASE}/{p.get('section', 'services')}/{p['slug']}</loc><lastmod>{p.get('updated', '2026-12-17')}</lastmod></url>\n" for p in PAGES)
    t = t.replace("  <url><loc>https://dasongtax.co.kr/yangdo</loc>", add + "  <url><loc>https://dasongtax.co.kr/yangdo</loc>", 1)
    open(sm, "w", encoding="utf-8").write(t)
    write_llms()
    print(f"built {len(PAGES)} service pages + llms.txt")


def write_llms():
    """AI 답변 서비스가 사이트 개요를 빨리 읽도록 site/llms.txt를 만든다."""
    d = json.load(open(os.path.join(SITE, "..", "news.json"), encoding="utf-8"))
    ck = sorted(d.get("checkups", []), key=lambda i: i["date"], reverse=True)
    B = BASE
    L = f"""# 다송세무회계 (송원근 세무사)

> 서울 송파구 문정동(법원로 92 파트너스1, 1동 5층 512호, 서울동부지방법원 맞은편)에 있는 세무사 사무소입니다. 대표 송원근 세무사(제54회 세무사시험 합격)가 양도소득세·상속세·증여세 신고, 개인사업자·법인 세무기장, 경정청구, 법인전환을 직접 상담하고 처리합니다. 전화 02-2039-0481, 평일 09:00~18:00, 네이버 예약 가능.

## 사무소 정보
- 상호: 다송세무회계 / 대표 세무사: 송원근 / 사업자등록번호: 841-19-01493
- 주소: 서울특별시 송파구 법원로 92 파트너스1, 1동 5층 512호 (문정역 3번 출구 도보 7분)
- 전화: 02-2039-0481 / 상담 예약: https://booking.naver.com/booking/6/bizes/703279
- 약력: 참세무법인 송파지점, 정일세무법인, 세무법인민화를 거쳐 다송세무회계 대표 세무사
- 채널: 네이버 블로그 https://blog.naver.com/taxkeun , 유튜브 {CHANNEL}

## 전문 세금분야 업무
""" + "".join(f"- [{p['short']}]({B}/services/{p['slug']}): {p['desc']}\n" for p in PAGES if p.get("section", "services") == "services") + """
## 업종별 세무
""" + "".join(f"- [{p['short']}]({B}/{p['section']}/{p['slug']}): {p['desc']}\n" for p in PAGES if p.get("section") == "industries") + f"""
## 세금 계산기
- [양도소득세 계산기]({B}/yangdo)
- [증여세 계산기]({B}/gift)
- [재산세 계산기]({B}/property)
- [종합부동산세 계산기]({B}/jongbu)

## 이런 분은 검토해 보세요 (세법 조문·판례 기반 환급·혜택 안내)
- [전체 목록]({B}/checkups/)
""" + "".join(f"- [{c['title']}]({B}/checkups/{c['id']}) ({c.get('tax')}, {c['date']})\n" for c in ck)
    open(os.path.join(SITE, "llms.txt"), "w", encoding="utf-8").write(L)


if __name__ == "__main__":
    main()
