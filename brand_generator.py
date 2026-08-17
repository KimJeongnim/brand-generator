import os
import json
import base64

from dotenv import load_dotenv
from google import genai
from google.genai import types


# ========================================
# 1. 환경변수 불러오기
# ========================================

load_dotenv()

api_key = os.getenv("GEMINI_API_KEY")

if not api_key:
    print("❌ GEMINI_API_KEY가 설정되지 않았습니다.")
    print(".env 파일을 확인해주세요.")
    exit()


# ========================================
# 2. Gemini 클라이언트 생성
# ========================================

client = genai.Client(api_key=api_key)


# ========================================
# 3. 프로그램 시작
# ========================================

print("🎨 AI 브랜드 아이덴티티 생성기")
print("=" * 40)


# ========================================
# 4. 브리프 파일 경로 및 출력 폴더 입력
# ========================================

brief_path = input("브랜드 브리프 JSON 파일 경로를 입력하세요: ").strip()

output_dir = input("출력 폴더 경로를 입력하세요 (엔터 시 ./output): ").strip()

if not output_dir:
    output_dir = "./output"

os.makedirs(output_dir, exist_ok=True)

print(f"📁 출력 폴더: {output_dir}")


# ========================================
# 5. JSON 파일 읽기
# ========================================

try:
    with open(brief_path, "r", encoding="utf-8") as file:
        brief = json.load(file)

    print("\n✅ 브랜드 브리프를 불러왔습니다.")

except FileNotFoundError:
    print(f"\n❌ 파일을 찾을 수 없습니다: {brief_path}")
    exit()

except json.JSONDecodeError:
    print("\n❌ JSON 형식이 올바르지 않습니다.")
    print("brief.json 내용을 확인해주세요.")
    exit()

except Exception as e:
    print("\n❌ 파일을 읽는 중 오류가 발생했습니다.")
    print(f"오류 내용: {e}")
    exit()


# ========================================
# 6. 필수 항목 확인
# ========================================

required_fields = ["industry", "target", "keywords"]

missing_fields = [
    field for field in required_fields
    if field not in brief
]

if missing_fields:
    print("\n❌ 필수 항목이 없습니다.")
    print(f"누락된 항목: {', '.join(missing_fields)}")
    exit()


# ========================================
# 7. 브리프 내용 출력
# ========================================

print("\n📋 브랜드 브리프")
print("-" * 40)

print(f"업종       : {brief['industry']}")
print(f"타겟       : {brief['target']}")
print(f"키워드     : {', '.join(brief['keywords'])}")
print(f"톤앤매너   : {brief.get('tone', '미입력')}")
print(f"경쟁사     : {', '.join(brief.get('competitors', [])) or '없음'}")
print(f"추가 요청  : {brief.get('notes', '없음')}")


# ========================================
# 8. 브랜드 네이밍 생성
# ========================================

print("\n[1/5] 브랜드 네이밍 확인 중...")

naming_file = os.path.join(output_dir, "naming.txt")

if os.path.exists(naming_file):
    # 이미 생성된 결과가 있으면 파일에서 불러오기
    with open(naming_file, "r", encoding="utf-8") as file:
        naming_result = file.read()

    print("✅ 저장된 브랜드 네이밍을 불러왔습니다.")

else:
    # 저장된 결과가 없을 경우에만 Gemini 호출
    print("🤖 새로운 브랜드 네이밍을 생성합니다...")

    naming_prompt = f"""
당신은 전문 브랜드 네이밍 전문가입니다.

다음 브랜드 브리프를 분석하여 어린이용 화장품 브랜드 이름을 만들어주세요.

[브랜드 브리프]
업종: {brief['industry']}
타겟: {brief['target']}
키워드: {', '.join(brief['keywords'])}
톤앤매너: {brief.get('tone', '')}
경쟁사: {', '.join(brief.get('competitors', []))}
추가 요청사항: {brief.get('notes', '')}

조건:
1. 브랜드명 후보를 5개 만들어주세요.
2. 어린이들이 좋아할 만큼 귀엽고 기억하기 쉬워야 합니다.
3. 부모가 보았을 때 안전하고 신뢰할 수 있는 느낌이 있어야 합니다.
4. 기존 경쟁사 브랜드와 혼동되지 않는 이름을 제안해주세요.
5. 한글 이름을 중심으로 하되 필요한 경우 영문 표기도 함께 제안해주세요.
6. 각 브랜드명마다 이름의 의미와 유래를 설명해주세요.
"""

    try:
        response = client.models.generate_content(
            model="gemini-3.5-flash",
            contents=naming_prompt
        )

        naming_result = response.text

        # 결과 저장
        with open(naming_file, "w", encoding="utf-8") as file:
            file.write(naming_result)

        print("✅ 브랜드 네이밍 생성 및 저장 완료!")

    except Exception as e:
        print("❌ 브랜드 네이밍 생성에 실패했습니다.")
        print(f"오류 내용: {e}")
        exit()

print("\n추천 브랜드명")
print("-" * 40)
print(naming_result)

# ========================================
# 9. 슬로건 불러오기
# ========================================

print("\n[2/5] 슬로건 확인 중...")

slogan_file = os.path.join(output_dir, "slogan.txt")

if os.path.exists(slogan_file):

    # 이미 생성된 슬로건이 있으면 파일에서 불러오기
    with open(slogan_file, "r", encoding="utf-8") as file:
        slogan_result = file.read()

    print("✅ 저장된 슬로건을 불러왔습니다.")

else:

    # 슬로건 파일이 없으면 프로그램 중단
    print("❌ slogan.txt 파일을 찾을 수 없습니다.")
    print(f"확인할 경로: {slogan_file}")
    exit()

print("\n추천 슬로건")
print("-" * 40)
print(slogan_result)


# ========================================
# 10. 브랜드 스토리 확인
# ========================================

print("\n[3/5] 브랜드 스토리 확인 중...")

story_file = os.path.join(output_dir, "story.txt")

if os.path.exists(story_file):

    # 이미 생성된 브랜드 스토리가 있으면 파일에서 불러오기
    with open(story_file, "r", encoding="utf-8") as file:
        story_result = file.read()

    print("✅ 저장된 브랜드 스토리를 불러왔습니다.")

else:

    # 브랜드 스토리 파일이 없을 경우에만 Gemini 호출
    print("🤖 새로운 브랜드 스토리를 생성합니다...")

    story_prompt = f"""
당신은 전문 브랜드 스토리텔러입니다.

다음 브랜드 브리프와 브랜드 네이밍, 슬로건을 바탕으로
어린이용 순한 화장품 브랜드의 브랜드 스토리를 작성해주세요.

[브랜드 브리프]
업종: {brief['industry']}
타겟: {brief['target']}
키워드: {', '.join(brief['keywords'])}
톤앤매너: {brief.get('tone', '')}
경쟁사: {', '.join(brief.get('competitors', []))}
추가 요청사항: {brief.get('notes', '')}

[브랜드 네이밍]
{naming_result}

[슬로건]
{slogan_result}

조건:
1. 브랜드 스토리는 300자 내외로 작성해주세요.
2. 브랜드가 왜 만들어졌는지 탄생 배경을 포함해주세요.
3. 아이들의 순수함과 건강한 피부를 지켜주고 싶은 마음을 담아주세요.
4. 부모가 안심하고 선택할 수 있는 브랜드 철학을 포함해주세요.
5. 아이들이 화장품을 사용하는 시간을 즐거운 경험으로 표현해주세요.
6. 앞으로 아이들과 함께 성장하는 브랜드의 비전을 포함해주세요.
7. 따뜻하고 사랑스러운 문체를 사용하되 부모에게 신뢰감을 줄 수 있어야 합니다.
8. 광고 문구처럼 과장하지 말고 자연스럽고 진정성 있게 작성해주세요.

브랜드 스토리만 작성해주세요.
"""

    try:
        response = client.models.generate_content(
            model="gemini-3.5-flash",
            contents=story_prompt
        )

        story_result = response.text

        # 생성 결과 저장
        with open(story_file, "w", encoding="utf-8") as file:
            file.write(story_result)

        print("✅ 브랜드 스토리 생성 및 저장 완료!")

    except Exception as e:
        print("❌ 브랜드 스토리 생성에 실패했습니다.")
        print(f"오류 내용: {e}")
        exit()

print("\n브랜드 스토리")
print("-" * 40)
print(story_result)

# ========================================
# 11. 컬러 팔레트 확인
# ========================================

print("\n[4/5] 컬러 팔레트 확인 중...")

color_file = os.path.join(output_dir, "color.txt")

if os.path.exists(color_file):

    # 이미 생성된 컬러 팔레트가 있으면 파일에서 불러오기
    with open(color_file, "r", encoding="utf-8") as file:
        color_result = file.read()

    print("✅ 저장된 컬러 팔레트를 불러왔습니다.")

else:

    # 컬러 팔레트 파일이 없을 경우에만 Gemini 호출
    print("🤖 새로운 컬러 팔레트를 생성합니다...")

    color_prompt = f"""
당신은 전문 브랜드 컬러 디렉터입니다.

다음 브랜드 정보를 분석하여 어린이용 순한 화장품 브랜드에
어울리는 컬러 팔레트를 추천해주세요.

[브랜드 브리프]
업종: {brief['industry']}
타겟: {brief['target']}
키워드: {', '.join(brief['keywords'])}
톤앤매너: {brief.get('tone', '')}
추가 요청사항: {brief.get('notes', '')}

[브랜드 네이밍]
{naming_result}

[슬로건]
{slogan_result}

[브랜드 스토리]
{story_result}

조건:
1. 메인 컬러는 1개를 추천해주세요.
2. 서브 컬러는 3개를 추천해주세요.
3. 모든 색상은 HEX 코드로 작성해주세요.
4. 어린이에게는 밝고 사랑스러운 느낌을 주세요.
5. 부모에게는 깨끗하고 안전하며 신뢰할 수 있는 느낌을 주세요.
6. 서로 조화롭게 사용할 수 있는 색상으로 구성해주세요.
7. 각 색상이 브랜드에 어울리는 이유를 간단히 설명해주세요.

다음 형식으로 작성해주세요.

메인 컬러:
HEX:
이유:

서브 컬러 1:
HEX:
이유:

서브 컬러 2:
HEX:
이유:

서브 컬러 3:
HEX:
이유:
"""

    try:
        response = client.models.generate_content(
            model="gemini-3.5-flash",
            contents=color_prompt
        )

        color_result = response.text

        # 생성 결과 저장
        with open(color_file, "w", encoding="utf-8") as file:
            file.write(color_result)

        print("✅ 컬러 팔레트 생성 및 저장 완료!")

    except Exception as e:
        print("❌ 컬러 팔레트 생성에 실패했습니다.")
        print(f"오류 내용: {e}")
        exit()

print("\n추천 컬러 팔레트")
print("-" * 40)
print(color_result)

# ========================================
# 12. 로고 콘셉트 확인
# ========================================

print("\n[5/5] 로고 시안 확인 중...")

logo_file = os.path.join(output_dir, "logo.txt")

if os.path.exists(logo_file):

    # 이미 생성된 로고 콘셉트가 있으면 파일에서 불러오기
    with open(logo_file, "r", encoding="utf-8") as file:
        logo_result = file.read()

    print("✅ 저장된 로고 콘셉트를 불러왔습니다.")

else:

    # 로고 콘셉트 파일이 없을 경우에만 Gemini 호출
    print("🤖 새로운 로고 콘셉트를 생성합니다...")

    logo_prompt = f"""
당신은 전문 브랜드 아이덴티티 디자이너입니다.

지금까지 생성된 브랜드 정보를 바탕으로
어린이용 순한 화장품 브랜드의 로고 디자인 콘셉트를 제안해주세요.

[브랜드 브리프]
업종: {brief['industry']}
타겟: {brief['target']}
키워드: {', '.join(brief['keywords'])}
톤앤매너: {brief.get('tone', '')}
추가 요청사항: {brief.get('notes', '')}

[브랜드 네이밍]
{naming_result}

[슬로건]
{slogan_result}

[브랜드 스토리]
{story_result}

[컬러 팔레트]
{color_result}

조건:
1. 가장 적합한 브랜드명 1개를 선택해주세요.
2. 로고의 전체적인 디자인 콘셉트를 설명해주세요.
3. 로고에 사용할 대표적인 상징이나 아이콘을 제안해주세요.
4. 어린이에게는 귀엽고 친근하게, 부모에게는 안전하고 신뢰감 있게
   보일 수 있도록 디자인해주세요.
5. 앞에서 생성된 컬러 팔레트와 자연스럽게 연결해주세요.
6. 추천 폰트 스타일을 설명해주세요.
7. 이미지 생성 AI에서 실제 로고를 제작할 수 있도록
   로고 이미지 생성 프롬프트를 작성해주세요.

다음 형식으로 작성해주세요.

선택 브랜드명:
로고 콘셉트:
대표 아이콘:
디자인 특징:
추천 폰트:
추천 컬러 활용:
이미지 생성 프롬프트:
"""

    try:
        response = client.models.generate_content(
            model="gemini-3.5-flash",
            contents=logo_prompt
        )

        logo_result = response.text

        # 생성 결과 저장
        with open(logo_file, "w", encoding="utf-8") as file:
            file.write(logo_result)

        print("✅ 로고 콘셉트 생성 및 저장 완료!")

    except Exception as e:
        print("❌ 로고 콘셉트 생성에 실패했습니다.")
        print(f"오류 내용: {e}")
        exit()

print("\n추천 로고 콘셉트")
print("-" * 40)
print(logo_result)

# ========================================
# 13. 최종 브랜드 아이덴티티 저장
# ========================================

print("\n📦 최종 브랜드 아이덴티티 저장 중...")

final_file = os.path.join(output_dir, "brand_identity.md")

try:
    with open(final_file, "w", encoding="utf-8") as file:

        file.write("# AI 브랜드 아이덴티티\n\n")

        file.write("## 1. 브랜드 브리프\n\n")
        file.write(f"- **업종:** {brief['industry']}\n")
        file.write(f"- **타겟:** {brief['target']}\n")
        file.write(f"- **키워드:** {', '.join(brief['keywords'])}\n")
        file.write(f"- **톤앤매너:** {brief.get('tone', '미입력')}\n")
        file.write(
            f"- **경쟁사:** "
            f"{', '.join(brief.get('competitors', [])) or '없음'}\n"
        )
        file.write(f"- **추가 요청:** {brief.get('notes', '없음')}\n\n")

        file.write("## 2. 브랜드 네이밍\n\n")
        file.write(naming_result)
        file.write("\n\n")

        file.write("## 3. 슬로건\n\n")
        file.write(slogan_result)
        file.write("\n\n")

        file.write("## 4. 브랜드 스토리\n\n")
        file.write(story_result)
        file.write("\n\n")

        file.write("## 5. 컬러 팔레트\n\n")
        file.write(color_result)
        file.write("\n\n")

        file.write("## 6. 로고 콘셉트\n\n")
        file.write(logo_result)
        file.write("\n")

    print("✅ 최종 브랜드 아이덴티티 저장 완료!")
    print(f"📄 저장 위치: {final_file}")

except Exception as e:
    print("❌ 최종 결과 저장에 실패했습니다.")
    print(f"오류 내용: {e}")

# ========================================
# 14. 최종 결과 JSON 저장
# ========================================

json_file = os.path.join(output_dir, "brand_result.json")

result_data = {
    "brand_brief": brief,
    "naming": naming_result,
    "slogan": slogan_result,
    "story": story_result,
    "color": color_result,
    "logo": logo_result
}

try:
    with open(json_file, "w", encoding="utf-8") as file:
        json.dump(result_data, file, ensure_ascii=False, indent=2)

    print("✅ JSON 결과 저장 완료!")
    print(f"📄 저장 위치: {json_file}")

except Exception as e:
    print("❌ JSON 결과 저장에 실패했습니다.")
    print(f"오류 내용: {e}")

# ========================================
# 15. 컬러 팔레트 PNG 생성
# ========================================

print("\n🎨 컬러 팔레트 이미지 생성 중...")

import re
import matplotlib.pyplot as plt

# 컬러 결과에서 HEX 코드 추출
hex_colors = re.findall(r'#[0-9A-Fa-f]{6}', color_result)

if len(hex_colors) >= 4:
    try:
        color_png = os.path.join(output_dir, "color_palette.png")

        fig, ax = plt.subplots(figsize=(8, 2))

        for i, color in enumerate(hex_colors):
            ax.add_patch(
                plt.Rectangle(
                    (i, 0),
                    1,
                    1,
                    color=color
                )
            )
            ax.text(
                i + 0.5,
                0.5,
                color,
                ha="center",
                va="center",
                fontsize=10
            )

        ax.set_xlim(0, len(hex_colors))
        ax.set_ylim(0, 1)
        ax.axis("off")

        plt.tight_layout()
        plt.savefig(color_png, dpi=150, bbox_inches="tight")
        plt.close()

        print("✅ 컬러 팔레트 PNG 저장 완료!")
        print(f"🖼️ 저장 위치: {color_png}")

    except Exception as e:
        print("❌ 컬러 팔레트 이미지 생성에 실패했습니다.")
        print(f"오류 내용: {e}")

else:
    print("❌ 컬러 HEX 코드를 충분히 찾지 못했습니다.")

# ========================================
# 16. 로고 시안 PNG 생성
# ========================================

print("\n🖼️ 로고 시안 생성 중...")

import base64

logo_prompt = f"""
{logo_result}

위의 로고 콘셉트를 바탕으로 실제 브랜드 로고 시안을 생성해주세요.

브랜드명은 반드시 다음과 같이 표현합니다:
도담포레 (DODAM FORET)

요구사항:
- 어린이용 순한 화장품 브랜드 로고
- 귀엽고 사랑스러운 분위기
- 부모에게는 안전하고 신뢰감 있는 자연주의 이미지
- 둥글고 부드러운 형태
- 숲속 요정 또는 나뭇잎을 활용한 심플한 아이콘
- 미니멀하고 전문적인 벡터 로고 스타일
- 화장품 패키지와 SNS 프로필에 사용하기 좋은 디자인
- 소프트 아프리콧 피치 #FFC6A5
- 파스텔 블루 #AFD5F0
- 세이지 그린 #B9D8C2
- 웜 크림 화이트 #F9F4EC
- 깔끔한 배경
- 불필요한 장식 최소화
"""

for i in range(1, 3):

    try:
        print(f"  🎨 로고 시안 {i} 생성 중...")

        response = client.models.generate_content(
            model="gemini-2.5-flash-image",
            contents=logo_prompt,
            config=types.GenerateContentConfig(
                response_modalities=["IMAGE"]
            )
        )

        image_saved = False

        for part in response.candidates[0].content.parts:

            if part.inline_data is not None:

                image_data = part.inline_data.data

                if isinstance(image_data, str):
                    image_data = base64.b64decode(image_data)

                logo_file = os.path.join(
                    output_dir,
                    f"logo_{i:02d}.png"
                )

                with open(logo_file, "wb") as file:
                    file.write(image_data)

                print(f"  ✅ 로고 시안 {i} 저장 완료!")
                print(f"  🖼️ 저장 위치: {logo_file}")

                image_saved = True
                break

        if not image_saved:
            print(f"  ⚠️ 로고 시안 {i}의 이미지 데이터를 찾지 못했습니다.")

    except Exception as e:
        print(f"  ❌ 로고 시안 {i} 생성 실패")
        print(f"  오류 내용: {e}")

print("\n✅ 로고 시안 생성 단계 완료!")

# ========================================
# 17. 최종 결과물 확인
# ========================================

print("\n📦 최종 결과물 확인 중...")

expected_files = [
    "brand_result.json",
    "color_palette.png",
    "logo_01.png",
    "logo_02.png"
]

print("\n📋 결과물 목록")

for filename in expected_files:

    file_path = os.path.join(output_dir, filename)

    if os.path.exists(file_path):
        file_size = os.path.getsize(file_path)

        print(f"  ✅ {filename}")
        print(f"     └─ 크기: {file_size:,} bytes")

    else:
        print(f"  ⚠️ {filename} 생성되지 않음")

print("\n📁 최종 결과 폴더")
print(f"   {output_dir}")

print("\n🎉 브랜드 아이덴티티 생성 작업이 완료되었습니다!")