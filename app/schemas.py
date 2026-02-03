from typing import Optional
from pydantic import BaseModel, EmailStr, Field, field_validator, ConfigDict
import re


class UserRegistrationSchema(BaseModel): 
    first_name: str = Field(
        ..., 
        min_length=2,
        max_length=100,
        description="Имя пользователя"
    )
    
    last_name: str = Field(
        ...,
        min_length=2,
        max_length=100,
        description="Фамилия пользователя"
    )
    
    email: EmailStr = Field(
        ...,
        description="Email адрес"
    )
    
    phone: str = Field(
        ...,
        min_length=10,
        max_length=20,
        description="Номер телефона"
    )
    
    password: str = Field(
        ...,
        min_length=6,
        max_length=100,
        description="Пароль (минимум 6 символов)"
    )
    
    password_confirm: str = Field(
        ...,
        description="Подтверждение пароля"
    )
    
    @field_validator('first_name', 'last_name')
    @classmethod
    def validate_name(cls, value: str) -> str:
        if not value.strip():
            raise ValueError('Имя не может быть пустым')
        
        if not re.match(r'^[а-яёА-ЯЁa-zA-Z\s\-]+$', value):
            raise ValueError('Имя может содержать только буквы, пробелы и дефисы')
        
        return value.strip().title()  
    
    @field_validator('phone')
    @classmethod
    def validate_phone(cls, value: str) -> str:
        cleaned = re.sub(r'[^\d+]', '', value)
        
        if not re.match(r'^(\+?7|8)?\d{10}$', cleaned):
            raise ValueError(
                'Некорректный формат телефона.'
                'Используйте формат: +7 (999) 123-45-67 или 89991234567'
            )
        
        return value
    
    @field_validator('password')
    @classmethod
    def validate_password(cls, value: str) -> str:
        if not value.strip():
            raise ValueError('Пароль не может состоять только из пробелов')

        return value
    
    def validate_passwords_match(self) -> 'UserRegistrationSchema':
        if self.password != self.password_confirm:
            raise ValueError('Пароли не совпадают')
        return self
    
    model_config = ConfigDict(str_strip_whitespace=True) 


class UserLoginSchema(BaseModel):
    email: EmailStr = Field(..., description="Email адрес")
    password: str = Field(..., min_length=1, description="Пароль")
    remember: bool = Field(default=False, description="Запомнить меня")
    
    model_config = ConfigDict(str_strip_whitespace=True)


class VerificationCodeSchema(BaseModel): 
    code: str = Field(
        ...,
        min_length=4,
        max_length=4,
        pattern=r'^\d{4}$',
        description="4-значный код подтверждения"
    )


class CartAddItemSchema(BaseModel):
    quantity: int = Field(
        default=1,
        ge=1,  
        le=100,  
        description="Количество книг"
    )
    

class CartUpdateItemSchema(BaseModel):
    quantity: int = Field(
        ...,
        ge=0, 
        le=100,
        description="Новое количество (0 для удаления)"
    )


class OrderCheckoutSchema(BaseModel):
    delivery_type: str = Field(
        ...,
        description="Тип доставки: pickup или delivery"
    )
    
    delivery_address: Optional[str] = Field(
        default=None,
        max_length=300,
        description="Адрес доставки"
    )
    
    @field_validator('delivery_type')
    @classmethod
    def validate_delivery_type(cls, value: str) -> str:
        allowed = ['pickup', 'delivery']
        if value not in allowed:
            raise ValueError(f'delivery_type должен быть {" или ".join(allowed)}')
        return value
    
    def validate_address_required(self) -> 'OrderCheckoutSchema':
        if self.delivery_type == 'delivery' and not self.delivery_address:
            raise ValueError('Для доставки необходимо указать адрес')
        
        if self.delivery_type == 'delivery' and len(self.delivery_address.strip()) < 10:
            raise ValueError('Адрес слишком короткий. Укажите полный адрес с индексом')
        
        return self
    
    model_config = ConfigDict(str_strip_whitespace=True)


class ReviewCreateSchema(BaseModel):
    rating: int = Field(
        ...,
        ge=1,
        le=5,
        description="Оценка от 1 до 5"
    )
    
    comment: Optional[str] = Field(
        default=None,
        max_length=2000,
        description="Текст отзыва (опционально)"
    )  
    
    @field_validator('comment')
    @classmethod
    def validate_comment(cls, value: Optional[str]) -> Optional[str]:
        if value is None:
            return None
        
        cleaned = ' '.join(value.split())
        
        if len(cleaned) < 5 and len(cleaned) > 0:
            raise ValueError('Комментарий слишком короткий (минимум 5 символов)')
        
        return cleaned if cleaned else None
    
    model_config = ConfigDict(str_strip_whitespace=True)


class SearchQuerySchema(BaseModel):
    q: str = Field(
        ...,
        max_length=200,
        description="Поисковый запрос"
    )
    
    @field_validator('q')
    @classmethod
    def validate_query(cls, value: str) -> str:
        cleaned = ' '.join(value.split())
        
        if len(cleaned) < 2:
            raise ValueError('Поисковый запрос слишком короткий (минимум 2 символа)')
        
        return cleaned
    
    model_config = ConfigDict(str_strip_whitespace=True)


def validate_form_data(schema_class: type[BaseModel], form_data: dict) -> tuple[BaseModel | None, dict]:
    try:
        validated = schema_class(**form_data)
        return validated, {}
    
    except Exception as e:
        errors = {}
        
        if hasattr(e, 'errors'):
            for error in e.errors():
                field = error['loc'][0]  
                message = error['msg']   
                errors[field] = message
        else:
            errors['general'] = str(e)
        
        return None, errors


def format_validation_errors(errors: dict) -> str:
    if not errors:
        return ""
    
    field_names = {
        'first_name': 'Имя',
        'last_name': 'Фамилия',
        'email': 'Email',
        'phone': 'Телефон',
        'password': 'Пароль',
        'password_confirm': 'Подтверждение пароля',
        'code': 'Код',
        'rating': 'Оценка',
        'comment': 'Комментарий',
        'delivery_type': 'Тип доставки',
        'delivery_address': 'Адрес доставки',
        'quantity': 'Количество',
        'q': 'Поисковый запрос',
    }
    
    messages = []
    for field, error in errors.items():
        field_name = field_names.get(field, field)
        messages.append(f"{field_name}: {error}")
    
    return "; ".join(messages)
