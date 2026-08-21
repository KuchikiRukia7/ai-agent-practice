class MemoryPolicy:
    """
    Decide whether a piece of information
    should be stored as long-term memory.
    """


    def should_store(self, content: str) -> bool:
        """
        Return True if content contains
        long-term valuable information.
        """

        keywords = [
            "我喜欢",
            "我习惯",
            "以后",
            "默认",
            "我的项目",
            "我是",
        ]

        for keyword in keywords:
            if keyword in content:
                return True

        return False