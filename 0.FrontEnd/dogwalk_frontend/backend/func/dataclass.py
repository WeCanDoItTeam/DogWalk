from pydantic import BaseModel, Field
from typing import Optional, List


#======== [ Data Class ] ========

# 강아지 정보
class DogInfoData(BaseModel):
    age: int = Field(gt=0, description="나이 (개월 수)")
    breed: str  = Field(min_length=1, max_length=20, description="견종명 (예: 말티즈, 푸들 등)")
    gender: str = Field(min_length=4, max_length=6, description="성별 (Male=수컷, Female=암컷)")
    weight: float = Field(gt=0, description="몸무게(kg), 0<만 가능")
    
# 사용자 위치 정보
class UserPosData(BaseModel):
    user_lat: float = Field(description="사용자의 현재 GPS 위도")
    user_lon: float = Field(description="사용자의 현재 GPS 경도")

class CourseRcommendRequest(BaseModel):
    dog_info: DogInfoData # 강아지 정보
    user_pos: UserPosData # 사용자 위치 정보

# 산책 시간 및 강도 추천
class WalkRecommendationData(BaseModel):
    duration_min: int = Field(description="추천 산책 시간(분)")
    intensity: int = Field(ge=1, le=3, description="산책 강도 (1=평지 및 건물 내, 2=약간의 경사로, 3=심한 경사로)")
    
class POIData(BaseModel):
    # MGMT_ID: int = Field(description="테이블 고유 ID")
    category: str = Field(description="카테고리 7개 (문화/식당/산책/병원/서비스/숙박/여행)")
    place_nm: str = Field(description="장소 명")
    latitude: float = Field(description="위도")
    longitude: float = Field(description="경도")
    land_address: str = Field(description="주소")
    cours_dc: Optional[str] = Field(default= None, description="산책로일 시 경로 표기")
    # lvl: int = Field(description="산책 강도 (1=평지 및 건물 내, 2=약간의 경사로, 3=심한 경사로)")
    poi_title: Optional[str] = Field(default= None, description="추천 아이템 제목")

class POIData_List(BaseModel):
    poi: List[POIData] = Field(description="선택된 장소 리스트")

class POIRecommendationData(BaseModel):
    radius: float = Field(description="반경 (km)") # 소수점 주의!!!!!!!!!!!!!!!!!
    poi: List[POIData] = Field(default_factory=list, description="POI 리스트")

class POIPlaceViewRequest(BaseModel):
    category: str = Field(description="카테고리: culture / eat / walk / hospital / trip / service / shop")
    radius: float = Field(description="반경 (km)")
    user_pos: UserPosData # 사용자 위치 정보

class FeedData(BaseModel):
    title: str = Field(description="제품명")
    description: str = Field(description="제품 설명")
    price: int = Field(description="가격")
    link: str = Field(description="출처 링크")
    image: str = Field(description="썸네일 이미지")

class FeedRecommendationData(BaseModel):
    feeds: List[FeedData] = Field(description="사료 추천 리스트")   
    snacks: List[FeedData] = Field(description="간식 추천 리스트")