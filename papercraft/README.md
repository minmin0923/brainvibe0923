# 냉장고 마을 친구들: 입체 종이접기 도안

음식과 동물을 합친 창작 캐릭터 8종의 A4 인쇄용 도안입니다. 인쇄할 파일은 `fridge-friends-papercraft.pdf`(33쪽)입니다.

- 배율 100%, 한 면, 160~200g 종이로 인쇄합니다. 2쪽의 5cm 선으로 크기를 확인합니다.
- 다시 만들기: `pip install shapely numpy` 후 `python3 papercraft/build.py`
- `characters.py`에서 색(`CAST`)과 그림을 바꾸면 전개도, 풀칠 날개, 완성 그림이 함께 바뀝니다.
- `engine.py`는 입체에서 전개도를 계산하고, 면이 겹치거나 모서리가 맞지 않으면 멈춥니다.
