# -*- coding: utf-8 -*-
"""
话题发现模块 - 从微博热搜、抖音热搜或自定义列表获取热门话题
"""

import random
import logging
from typing import List, Optional

import requests


class TopicDiscovery:
    """热门话题发现器"""

    def __init__(self, config: dict):
        """
        初始化话题发现器

        Args:
            config: 配置字典，包含source、custom_topics等配置
        """
        self.config = config
        self.source = config.get("source", "weibo")
        self.custom_topics = config.get("custom_topics", [])
        self.logger = logging.getLogger(__name__)

    def get_trending_topics(self) -> List[str]:
        """
        获取热门话题列表

        Returns:
            话题列表
        """
        if self.source == "weibo":
            return self._get_weibo_topics()
        elif self.source == "douyin":
            return self._get_douyin_topics()
        elif self.source == "custom":
            return self.custom_topics
        else:
            self.logger.warning(f"未知的话题来源: {self.source}，使用自定义话题")
            return self.custom_topics

    def get_random_topic(self) -> str:
        """
        获取随机话题

        Returns:
            随机选中的话题字符串
        """
        topics = self.get_trending_topics()

        if not topics:
            # 如果获取失败，使用默认话题
            topics = [
                "科技趋势", "美食探店", "旅行攻略", "健身打卡",
                "时尚穿搭", "音乐分享", "电影推荐", "读书心得"
            ]
            self.logger.warning(f"话题列表为空，使用默认话题: {topics}")

        topic = random.choice(topics)
        self.logger.info(f"随机选择话题: {topic}")
        return topic

    def _get_weibo_topics(self) -> List[str]:
        """
        从微博热搜API获取话题

        Returns:
            微博热搜话题列表
        """
        api_url = self.config.get("weibo_api", "https://weibo.com/ajax/side/hotSearch")

        try:
            self.logger.debug(f"正在请求微博热搜API: {api_url}")
            response = requests.get(api_url, timeout=10)
            response.raise_for_status()

            data = response.json()
            topics = []

            if data.get("ok") == 1:
                hot_list = data.get("data", {}).get("hot", [])
                for item in hot_list:
                    word = item.get("word", "")
                    if word:
                        topics.append(word)

            self.logger.info(f"从微博获取到 {len(topics)} 个热门话题")
            return topics

        except requests.RequestException as e:
            self.logger.error(f"请求微博热搜API失败: {e}")
            return self._get_fallback_topics()

    def _get_douyin_topics(self) -> List[str]:
        """
        从抖音热搜获取话题

        Note: 抖音热搜API需要登录态，此处使用备用方案
        返回预设的热门话题列表

        Returns:
            抖音热门话题列表
        """
        # 抖音热搜API通常需要逆向，此处使用常见热搜话题作为备用
        douyin_topics = [
            "每日打卡", "今日份好物", "生活小技巧", "职场干货",
            "vlog日常", "种草推荐", "同城热点", "热搜话题"
        ]
        self.logger.info("使用抖音备用话题列表")
        return douyin_topics

    def _get_fallback_topics(self) -> List[str]:
        """
        获取备用话题列表（当API请求失败时）

        Returns:
            备用话题列表
        """
        fallback = [
            "科技数码", "美食烹饪", "旅行见闻", "健身打卡",
            "时尚潮流", "音乐分享", "影视推荐", "读书笔记",
            "萌宠日常", "搞笑瞬间", "生活技巧", "职场心得"
        ]
        random.shuffle(fallback)
        return fallback[:10]