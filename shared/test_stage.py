"""python3 shared/test_stage.py"""
import stage

report = {"errors": ["Lid: 12 zero-area UV faces", "z-fighting: Body<->Lid"]}
assert stage.qa_errors(report) == ["z-fighting: Body<->Lid"]
assert stage.marked('noise\n##JSON##{"iou": 0.9}\n', "##JSON##") == {"iou": 0.9}
try:
    stage.marked("crashed", "##JSON##")
except SystemExit:
    print("ok")
else:
    raise AssertionError("missing result must stop")
