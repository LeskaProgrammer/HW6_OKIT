from __future__ import annotations

import base64
from typing import Any, ClassVar

from javaobj import JavaClass, JavaObject, JavaString, dumps, loads
from javaobj.constants import ClassDescFlags


class _JavaNumber(JavaObject):
    def __init__(self, value: int | float, classdesc: JavaClass) -> None:
        super().__init__()
        self.classdesc = classdesc
        self.value = value


class OperationResponse:
    SUCCEED = 0
    ALREADY_LOGGED = 1
    NOT_LOGGED = 2
    NO_USER_INCORRECT_PASSWORD = 3
    INCORRECT_RESPONSE = 4
    UNDEFINED_ERROR = 5
    INCORRECT_SESSION = 6
    NO_MONEY = 7
    ENCODING_ERROR = 8
    ALREADY_INITIATED = 9
    NULL_ARGUMENT = 10
    CONNECTION_ERROR = 11

    ACCOUNT_MANAGER_RESPONSE: ClassVar[OperationResponse]
    NO_USER_INCORRECT_PASSWORD_RESPONSE: ClassVar[OperationResponse]
    UNDEFINED_ERROR_RESPONSE: ClassVar[OperationResponse]
    NOT_LOGGED_RESPONSE: ClassVar[OperationResponse]
    INCORRECT_SESSION_RESPONSE: ClassVar[OperationResponse]
    SUCCEED_RESPONSE: ClassVar[OperationResponse]
    NO_MONEY_RESPONSE: ClassVar[OperationResponse]
    ENCODING_ERROR_RESPONSE: ClassVar[OperationResponse]
    ALREADY_INITIATED_RESPONSE: ClassVar[OperationResponse]
    NULL_ARGUMENT_EXCEPTION: ClassVar[OperationResponse]
    CONNECTION_ERROR_RESPONSE: ClassVar[OperationResponse]

    def __init__(self, code: int, body: Any = None) -> None:
        self.code = code
        self.body = body

    def to_result_string(self) -> str:
        if self.body is None:
            return str(self.code)
        if isinstance(self.body, OperationResponse):
            return f"{self.code}|3|{self.body.to_result_string()}"
        if isinstance(self.body, str):
            return f"{self.code}|1|{self.body}"
        return f"{self.code}|2|{self._response_to_string(self.body)}"

    @classmethod
    def from_string(cls, string: str) -> OperationResponse:
        try:
            parts = string.split("|", 2)
            code = int(parts[0])
            if len(parts) == 1 and code >= 0:
                return cls(code)
            return cls._from_parts(code, parts)
        except (ValueError, RuntimeError):
            return cls(cls.UNDEFINED_ERROR, string)

    @classmethod
    def _from_parts(cls, code: int, parts: list[str]) -> OperationResponse:
        if len(parts) != 3:
            raise ValueError("Response must contain a code, mode and body")
        mode = int(parts[1])
        body = parts[2]
        if mode == 1:
            return cls(code, body)
        if mode == 2:
            return cls(code, cls._response_from_string(body))
        if mode == 3:
            return cls(code, cls.from_string(body))
        raise ValueError(f"Unsupported response mode: {mode}")

    @classmethod
    def code_to_error_message(cls, code: int) -> str:
        messages = {
            cls.SUCCEED: "SUCCEED",
            cls.ALREADY_LOGGED: "ALREADY LOGGED OR REGISTERED",
            cls.NOT_LOGGED: "NOT LOGGED",
            cls.NO_USER_INCORRECT_PASSWORD: "INCORRECT PASSWORD OR NO SUCH USER",
            cls.INCORRECT_RESPONSE: "INCORRECT RESPONCE",
            cls.UNDEFINED_ERROR: "UNDEFINED ERROR",
            cls.INCORRECT_SESSION: "INCORRECT SESSION NUMBER",
            cls.NO_MONEY: "NOT ENOUGH MONEYS ON BALANCE",
            cls.ENCODING_ERROR: "ENCODING CANNOT BE MADE",
            cls.ALREADY_INITIATED: "ACCOUNT WAS ALREADY INITIATED",
            cls.NULL_ARGUMENT: "Null argument is prohibited",
            cls.CONNECTION_ERROR: "No connection to server",
        }
        return messages.get(code, f"CODE_{code}")

    def __str__(self) -> str:
        message = self.code_to_error_message(self.code)
        if self.body is not None:
            message += f"[{self.body}]"
        return message

    @staticmethod
    def _java_number(obj: Any) -> _JavaNumber:
        if type(obj) is int:
            name, serial_uid, field_type = "java.lang.Long", 4290774380558885855, "J"
        elif type(obj) is float:
            name, serial_uid, field_type = "java.lang.Double", -9172774392245257468, "D"
        else:
            raise TypeError("Binary response body must be an int or float")

        superclass = JavaClass()
        superclass.name = "java.lang.Number"
        superclass.serialVersionUID = -8742448824652078965
        superclass.flags = ClassDescFlags.SC_SERIALIZABLE
        classdesc = JavaClass()
        classdesc.name = name
        classdesc.serialVersionUID = serial_uid
        classdesc.flags = ClassDescFlags.SC_SERIALIZABLE
        classdesc.fields_names = ["value"]
        classdesc.fields_types = [JavaString(field_type)]
        classdesc.superclass = superclass
        return _JavaNumber(obj, classdesc)

    @classmethod
    def _response_to_string(cls, obj: Any) -> str:
        try:
            serialized = dumps(cls._java_number(obj))
            return base64.b64encode(serialized).decode("ascii")
        except Exception as exc:
            raise RuntimeError(f"Serialization error: {exc}") from exc

    @staticmethod
    def _response_from_string(string: str) -> Any:
        try:
            data = base64.b64decode(string, validate=True)
            java_obj = loads(data)
            return java_obj.value
        except Exception as exc:
            raise RuntimeError(f"Deserialization error: {exc}") from exc


OperationResponse.ACCOUNT_MANAGER_RESPONSE = OperationResponse(
    OperationResponse.ALREADY_LOGGED
)
OperationResponse.NO_USER_INCORRECT_PASSWORD_RESPONSE = OperationResponse(
    OperationResponse.NO_USER_INCORRECT_PASSWORD
)
OperationResponse.UNDEFINED_ERROR_RESPONSE = OperationResponse(
    OperationResponse.UNDEFINED_ERROR
)
OperationResponse.NOT_LOGGED_RESPONSE = OperationResponse(OperationResponse.NOT_LOGGED)
OperationResponse.INCORRECT_SESSION_RESPONSE = OperationResponse(
    OperationResponse.INCORRECT_SESSION
)
OperationResponse.SUCCEED_RESPONSE = OperationResponse(OperationResponse.SUCCEED)
OperationResponse.NO_MONEY_RESPONSE = OperationResponse(OperationResponse.NO_MONEY)
OperationResponse.ENCODING_ERROR_RESPONSE = OperationResponse(
    OperationResponse.ENCODING_ERROR
)
OperationResponse.ALREADY_INITIATED_RESPONSE = OperationResponse(
    OperationResponse.ALREADY_INITIATED
)
OperationResponse.NULL_ARGUMENT_EXCEPTION = OperationResponse(
    OperationResponse.NULL_ARGUMENT
)
OperationResponse.CONNECTION_ERROR_RESPONSE = OperationResponse(
    OperationResponse.CONNECTION_ERROR
)
