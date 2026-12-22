def test_project_package_imports():
    import src

    assert src.__file__ is not None
