from core.filter_preset import FilterPreset, FilterStack

def test_preset_serialization():
    preset = FilterPreset("Blur", {"ksize": 3})
    d = preset.to_dict()
    assert d["filter_name"] == "Blur"
    assert d["params"]["ksize"] == 3
    p2 = FilterPreset.from_dict(d)
    assert p2.filter_name == "Blur"
    assert p2.params["ksize"] == 3

def test_stack_serialization():
    p1 = FilterPreset("Blur", {"ksize": 3})
    p2 = FilterPreset("Dilate", {"kernel_size": 5})
    stack = FilterStack([p1, p2])
    d = stack.to_dict()
    s2 = FilterStack.from_dict(d)
    assert len(s2.presets) == 2
    assert s2.presets[0].filter_name == "Blur"
