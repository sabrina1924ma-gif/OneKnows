"""
鍘婚噸鏈嶅姟 ?闃叉鍚屼竴绡囨枃绔犻噸澶嶅叆搴?
鍘婚噸绛栫暐歎RL SHA-256 鍝堝笇
  涓轰粈涔堢敤 URL 鑰屼笉鏄爣棰橈紵
    - URL 鏄敮涓€鏍囪瘑屾爣棰樺彲鑳借涓嶅悓鏉ユ簮杞浇浣?URL 涓嶅悓堣繖鏄悎鐞嗙殑?    - 鍚屼竴 URL 鐨勫娆￠噰闆嗕竴瀹氭槸閲嶅鐨?    - SHA-256 纰版挒姒傜巼鍙拷鐣ヤ笉璁?
  涓轰粈涔堜笉ㄥ唴瀹圭浉浼煎害?    - 璁＄畻寮€閿€澶э紙闇€瑕?embedding + 鍚戦噺鎼滅储?    - V1 鏁版嵁閲忕骇堟棩澧?200-500 绡囷級鏃犻渶濡傛澶嶆潅
    - V2 濡傛灉闇€瑕佸幓閲?鐩稿悓鍐呭涓嶅悓鏉ユ簮杞浇"屽彲寮曞叆鍐呭鍝堝笇
"""

import hashlib
from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession
from ..models.article import Article


def url_hash(url: str) -> str:
    """
    熸垚 URL 鐨?SHA-256 鎸囩汗

    瀵?URL 鍋氭爣鍑嗗寲澶勭悊堝幓绌烘牸 + 灏忓啓夊悗鍐嶅搱甯岋紝
    閬垮厤鍥犲井灏忓樊寮傦紙鏈熬绌烘牸銆佸ぇ灏忓啓夊鑷寸殑閲嶅鍏ュ簱銆?    """
    normalized = url.strip().lower()
    return hashlib.sha256(normalized.encode()).hexdigest()


async def is_duplicate(db: AsyncSession, url: str) -> bool:
    """
    妫€鏌ュ崟涓?URL 鏄惁宸插瓨鍦ㄤ簬鏁版嵁搴?
    ㄤ簬閲囬泦娴佺▼涓殑閫愭潯鍘婚噸鍒ゆ柇銆?    鏁堢巼氬湪 url_hash 鍞竴绱㈠紩涓婃煡璇紝O(log n)
    """
    h = url_hash(url)
    result = await db.execute(
        select(Article.id).where(Article.url_hash == h)
    )
    return result.scalar() is not None


async def filter_new_urls(db: AsyncSession, urls: list[str]) -> list[str]:
    """
    浠?URL 鍒楄〃涓繃婊ゅ嚭灏氭湭鍏ュ簱鐨?
    鎵归噺妫€鏌ワ紝涓€娆?SQL 鏌ヨ鎼炲畾屾瘮閫愭潯 is_duplicate() 鏁堢巼鏇撮珮銆?    閫傜敤浜?API 杩斿洖涓€鎵圭粨鏋滃悗鍏堣繃婊ゅ啀閲囬泦鐨勫満鏅€?    """
    if not urls:
        return []

    # 鏋勫缓 url ?hash 鐨勬槧灏?    hash_to_url = {url_hash(u): u for u in urls}

    # 鏌ヨ鍝簺鍝堝笇宸插瓨鍦?    result = await db.execute(
        select(Article.url_hash).where(Article.url_hash.in_(list(hash_to_url.keys())))
    )
    existing_hashes = set(result.scalars().all())

    # 杩斿洖鏈叆搴撶殑 URL
    return [hash_to_url[h] for h in hash_to_url if h not in existing_hashes]
