"""配置管理：从环境变量 / .env 读取，类型安全。

使用 pydantic-settings，所有配置集中在 Settings，通过 get_settings() 单例获取。
后续阶段（P2 模型、P3 存储）在此扩展对应字段即可。
"""
from __future__ import annotations

from functools import lru_cache
from typing import Annotated, Literal

from pydantic import field_validator
from pydantic_settings import BaseSettings, NoDecode, SettingsConfigDict


class Settings(BaseSettings):
    model_config = SettingsConfigDict(
        env_file=".env",
        env_file_encoding="utf-8",
        case_sensitive=False,
        extra="ignore",
    )

    # ---- 应用 ----
    app_name: str = "Chatbot"
    app_version: str = "0.1.0"
    environment: Literal["development", "production"] = "development"
    debug: bool = True

    # ---- 服务 ----
    host: str = "0.0.0.0"
    port: int = 8000

    # ---- 日志 ----
    log_level: Literal["DEBUG", "INFO", "WARNING", "ERROR"] = "INFO"
    log_json: bool = False

    # ---- CORS ----
    # NoDecode: 关闭 pydantic-settings 对 list 的 JSON 自动解码，
    # 交给下面的 validator 处理逗号分隔字符串。
    cors_origins: Annotated[list[str], NoDecode] = [
        "http://localhost:5173",
        "http://127.0.0.1:5173",
    ]

    # ---- 模型（OpenAI 兼容）----
    # 未配置 openai_api_key 时，LLM 服务自动降级为流式 mock，便于无 Key 开发。
    openai_api_key: str | None = None
    openai_base_url: str = "https://api.openai.com/v1"
    openai_model: str = "gpt-4o-mini"
    llm_temperature: float = 0.7
    llm_request_timeout: float = 30.0
    llm_max_retries: int = 2  # 首个 token 前失败的重试次数
    llm_retry_backoff: float = 1.0  # 重试退避基数（秒）

    # 可切换的模型列表（同一 OpenAI 兼容网关下的不同模型名）。
    # 逗号分隔；前端下拉据此渲染。
    available_models: Annotated[list[str], NoDecode] = [
        "gpt-4o-mini",
        "gpt-4o",
        "deepseek-chat",
    ]

    @field_validator("available_models", mode="before")
    @classmethod
    def _split_models(cls, v: object) -> object:
        if isinstance(v, str):
            return [item.strip() for item in v.split(",") if item.strip()]
        return v

    # ---- 存储 ----
    database_url: str = "sqlite+aiosqlite:///./chatbot.db"

    @property
    def llm_enabled(self) -> bool:
        """是否已配置真实模型（否则走 mock）。"""
        return bool(self.openai_api_key)

    @property
    def default_model(self) -> str:
        """默认选中的模型：优先 openai_model，否则列表首个。"""
        if self.openai_model in self.available_models:
            return self.openai_model
        return self.available_models[0] if self.available_models else self.openai_model

    @field_validator("cors_origins", mode="before")
    @classmethod
    def _split_cors(cls, v: object) -> object:
        """支持 .env 里用逗号分隔的字符串写法。"""
        if isinstance(v, str):
            return [item.strip() for item in v.split(",") if item.strip()]
        return v


@lru_cache
def get_settings() -> Settings:
    """全局单例配置。lru_cache 保证只解析一次。"""
    return Settings()
