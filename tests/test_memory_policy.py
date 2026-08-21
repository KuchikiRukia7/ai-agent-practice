from memory_policy import MemoryPolicy


def test_should_store_user_preference():

    policy = MemoryPolicy()

    result = policy.should_store(
        "我喜欢使用Python"
    )

    assert result is True



def test_should_store_project_information():

    policy = MemoryPolicy()

    result = policy.should_store(
        "我的项目是海上风机基础研究"
    )

    assert result is True



def test_should_not_store_normal_chat():

    policy = MemoryPolicy()

    result = policy.should_store(
        "你好"
    )

    assert result is False



def test_should_not_store_temporary_result():

    policy = MemoryPolicy()

    result = policy.should_store(
        "12加8等于20"
    )

    assert result is False