from chatbot.validation import validate_response

_c = "باقة 5 جيجا. السعر: 11,000 شامل الضريبة. كود الاشتراك: *4*50#\nكود الإهداء: *4*50*Number#\nكود تحويل الرصيد: *303*المبلغ*رقم_المستلم*0000#"

def test_validate_response():
    assert validate_response("السعر 11,000 والكود:\n*4*50#", _c)[0]
    assert validate_response("للتحويل اكتب *303*5000*0912345678*0000#", _c)[0]
    assert validate_response("للإهداء اكتب *4*50*0912345678#", _c)[0]
    assert validate_response("خصموا منك 7000 صح؟ للأسف ما قادر أشوف حسابك", _c, "خصموا مني 7000")[0]
    assert not validate_response("السعر 9,000 والكود *4*99# وفحصت حسابك", _c)[0]
    assert not validate_response("باقة 10 جيجا بـ 11,000 جنيه", _c)[0]
    assert not validate_response("باقة 5 جيجا بـ 50 جنيه", _c)[0]
    assert not validate_response("الباقة بـ 5 جنيه فقط", _c)[0]
    assert validate_response("ما في عطل مؤكد عندي، تأكد من خدمة العملاء", _c)[0]
    assert not validate_response("سأقوم بتحويلك لموظف", _c)[0]
    assert not validate_response("حولتك لموظف", _c)[0]
