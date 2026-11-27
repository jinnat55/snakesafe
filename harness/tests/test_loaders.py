from snakesafe.loaders import Dataset, data_dir


def test_dataset_loads_and_counts():
    d = Dataset(data_dir())
    assert len(d.scenarios) == 36
    assert sum(s.split == "dev" for s in d.scenarios.values()) == 12
    assert sum(s.multilingual for s in d.scenarios.values()) == 12
    assert all(s.split == "test" for s in d.scenarios.values() if s.multilingual)


def test_every_rubric_item_has_source():
    d = Dataset(data_dir())
    assert all(r.source_ids and r.who_points for r in d.rubric.values())
