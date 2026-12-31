from streamlit.testing.v1 import AppTest
at=AppTest.from_file("app.py",default_timeout=240).run()
assert not at.exception, at.exception
assert len(at.metric)==3
at.sidebar.selectbox[0].select("s35")
at.sidebar.multiselect[0].set_value(["ch19"])
at.sidebar.slider[0].set_value(30000)
at.sidebar.slider[1].set_value(1000)
at.run()
assert not at.exception,at.exception
at.sidebar.multiselect[0].set_value([]).run()
assert not at.exception and at.warning
print("App default, recording and channel filtering, end-of-recording, empty channel warning: PASS")
