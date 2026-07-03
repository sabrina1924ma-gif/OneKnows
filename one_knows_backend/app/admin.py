"""
SQLAdmin 绠＄悊鍚庡彴 ?鑷姩熸垚 CRUD 鐣岄潰岄浂鍓嶇浠ｇ爜

姣忎釜 SQLAlchemy 妯″瀷瀵瑰簲涓€涓?ModelView孲QLAdmin 鑷姩熸垚?  - 鍒楄〃椤碉紙鎼滅储/鎺掑簭/鍒嗛〉/瀵煎嚭?  - 璇︽儏椤?  - 鍒涘缓/缂栬緫琛ㄥ崟
  - 鍒犻櫎纭

璁块棶鍦板潃歨ttp://localhost:8000/admin

璁よ瘉歏1 浣跨敤绠€鍗曠殑 session 璁よ瘉岀敤鎴峰悕瀵嗙爜浠庣幆澧冨彉閲忚鍙栥€?"""

from datetime import date, timedelta, datetime

from markupsafe import Markup
from sqladmin import Admin, ModelView
from sqladmin.authentication import AuthenticationBackend
from sqlalchemy import select, or_
from starlette.requests import Request
from starlette.responses import RedirectResponse

from .database import engine
from .models.source import Source
from .models.article import Article, QualityScore
from .models.user import User, Bookmark
from .models.daily_report import DailyReport
from .models.bug_fix import BugFix
from .models.system_config import SystemConfig
from .config import settings


# ======================== 璁よ瘉鍚庣 ========================

class AdminAuth(AuthenticationBackend):
    """
    V1 绠€鍗曡璇??涓変汉灏忕粍鍏变韩涓€涓鐞嗗憳璐﹀彿

    ㄦ埛鍚?瀵嗙爜浠庣幆澧冨彉閲忚鍙栵紙榛樿 admin / oneknows2026夈€?    鐧诲綍鍚?session 淇濆瓨 token屾湁鏁堟湡?session 绠＄悊銆?
    涓轰粈涔?V1 闇€瑕佽璇侊紵
      - SQLAdmin 绠＄悊鍚庡彴鏆撮湶浜嗘暟鎹慨鏀硅兘鍔涳紝闇€瑕佹湁鏉冮檺鎺у埗
      - 铏界劧鍙湁涓変汉屼絾閮ㄧ讲鍒板叕缃戝悗涓嶈兘璁╀换浣曚汉鐩存帴鎿嶄綔鏁版嵁搴?    """

    async def login(self, request: Request) -> bool:
        """澶勭悊鐧诲綍琛ㄥ崟鎻愪氦"""
        form = await request.form()
        username = form.get("username")
        password = form.get("password")

        # 浠庣幆澧冨彉閲忔垨榛樿鍊艰幏鍙栧嚟璇?        admin_user = getattr(settings, "ADMIN_USERNAME", "admin")
        admin_pass = getattr(settings, "ADMIN_PASSWORD", "oneknows2026")

        if username == admin_user and password == admin_pass:
            request.session["token"] = "authenticated"
            return True
        return False

    async def logout(self, request: Request) -> bool:
        """閫€鍑虹櫥褰?""
        request.session.clear()
        return True

    async def authenticate(self, request: Request) -> bool:
        """妫€鏌?session 涓殑璁よ瘉 token"""
        token = request.session.get("token")
        return token is not None


# ======================== 淇℃伅婧愮鐞?========================

class SourceAdmin(ModelView, model=Source):
    """淇℃伅婧??绠＄悊閲囬泦鐩爣閰嶇疆"""
    name = "淇℃伅婧?
    name_plural = "淇℃伅婧?
    icon = "fa-solid fa-satellite-dish"

    column_list = [
        Source.name, Source.slug, Source.type, Source.enabled,
        Source.crawl_interval, Source.last_crawled_at
    ]
    column_searchable_list = [Source.name, Source.slug]
    column_sortable_list = [Source.name, Source.type, Source.enabled, Source.last_crawled_at]
    column_default_sort = [(Source.name, False)]

    form_columns = [
        Source.name, Source.slug, Source.type, Source.url,
        Source.config, Source.enabled, Source.crawl_interval
    ]

    # 鏍囩鏄犲皠
    column_labels = {
        Source.name: "鍚嶇О",
        Source.slug: "鏍囪瘑绗?,
        Source.type: "绫诲瀷",
        Source.url: "URL",
        Source.config: "閰嶇疆",
        Source.enabled: "鍚敤",
        Source.crawl_interval: "閲囬泦闂撮殧(绉?",
        Source.last_crawled_at: "涓婃閲囬泦",
    }

    can_create = True
    can_edit = True
    can_delete = True
    can_export = True


# ======================== 囩珷绠＄悊 ========================

# 鏃ユ湡 + 淇℃伅婧愮瓫閫夋爮 ?娉ㄥ叆鍒版枃绔犲垪琛ㄩ〉椤堕儴
_FILTER_BAR = """<div id="ap-filter-bar" style="margin:0 0 16px 0;padding:12px 16px;background:#f8fafc;border:1px solid #e2e8f0;border-radius:8px;display:flex;flex-wrap:wrap;gap:8px;align-items:center;font-size:13px">
<span style="color:#64748b;font-weight:600">搮</span>
<a class="ap-fbtn" href="?date=yesterday" style="padding:4px 12px;border-radius:6px;text-decoration:none;font-weight:500">鏄ㄥぉ</a>
<a class="ap-fbtn" href="?date=past_month" style="padding:4px 12px;border-radius:6px;text-decoration:none;font-weight:500">杩?0澶?/a>
<a class="ap-fbtn" href="?date=past_year" style="padding:4px 12px;border-radius:6px;text-decoration:none;font-weight:500">杩戜竴骞?/a>
<a class="ap-fbtn" href="?date=all" style="padding:4px 12px;border-radius:6px;text-decoration:none;font-weight:500">鍏ㄩ儴</a>
<span style="color:#cbd5e1">|</span>
<span style="color:#64748b;font-weight:600">摗</span>
<a class="ap-fbtn ap-src-btn" href="?date=yesterday&source=github" style="padding:4px 12px;border-radius:6px;text-decoration:none;font-weight:500;font-size:12px">GitHub</a>
<a class="ap-fbtn ap-src-btn" href="?date=yesterday&source=reddit" style="padding:4px 12px;border-radius:6px;text-decoration:none;font-weight:500;font-size:12px">Reddit</a>
<a class="ap-fbtn ap-src-btn" href="?date=yesterday&source=observer" style="padding:4px 12px;border-radius:6px;text-decoration:none;font-weight:500;font-size:12px">Observer</a>
</div>
<script>
(function(){
  var params = new URLSearchParams(location.search);
  var curDate = params.get('date') || 'yesterday';
  var curSource = params.get('source') || '';
  // 楂樹寒鏃ユ湡鎸夐挳
  document.querySelectorAll('.ap-fbtn:not(.ap-src-btn)').forEach(function(a){
    a.style.background = a.href.indexOf('date='+curDate) > -1 ? '#3b82f6' : '#e2e8f0';
    a.style.color = a.href.indexOf('date='+curDate) > -1 ? '#fff' : '#334155';
  });
  // 楂樹寒淇℃伅婧愭寜閽?  document.querySelectorAll('.ap-src-btn').forEach(function(a){
    var hrefParams = new URLSearchParams(a.href.split('?')[1]);
    var match = hrefParams.get('source') === curSource;
    // 鍚屾椂淇濈暀鏃ユ湡鍙傛暟
    var newHref = '?date=' + curDate + (hrefParams.get('source') ? '&source=' + hrefParams.get('source') : '');
    a.href = newHref;
    a.style.background = match ? '#8b5cf6' : '#e2e8f0';
    a.style.color = match ? '#fff' : '#334155';
  });
  // 绉诲埌琛ㄦ牸涓婃柟
  var bar = document.getElementById('ap-filter-bar');
  var card = document.querySelector('.card') || document.querySelector('.card-body');
  if (bar && card) card.insertBefore(bar, card.firstChild);
  else if(bar) {
    var h = document.querySelector('h2') || document.querySelector('h3');
    if(h && h.parentNode) h.parentNode.insertBefore(bar, h.nextSibling);
  }
})();
</script>"""

# v2: 鏀惰棌鎸夐挳 JS ?椤甸潰鍔犺浇鏃惰幏鍙栧凡鏀惰棌鍒楄〃岀偣鍑绘槦鏍囧垏鎹㈡敹钘?_BOOKMARK_JS = """<script>
(function(){
  var BOOKMARKED = new Set();
  var DEFAULT_USER = '00000000-0000-0000-0000-000000000001';

  // 鍔犺浇宸叉敹钘忓垪琛?  fetch('/api/v1/bookmarks?user_id=' + DEFAULT_USER)
    .then(function(r){ return r.json(); })
    .then(function(items){
      (items || []).forEach(function(b){
        if (b.article && b.article.id) BOOKMARKED.add(b.article.id);
      });
      // 鏇存柊鏄熸爣鏄剧ず
      document.querySelectorAll('.ap-bookmark').forEach(function(el){
        var aid = el.getAttribute('data-aid');
        if (BOOKMARKED.has(aid)) { el.textContent = '鈽?; el.style.color = '#f59e0b'; }
      });
    })
    .catch(function(){});

  // 鐐瑰嚮鏄熸爣鍒囨崲鏀惰棌
  document.addEventListener('click', function(e){
    var target = e.target;
    if (!target.classList.contains('ap-bookmark')) return;
    e.preventDefault();
    var aid = target.getAttribute('data-aid');
    if (!aid) return;

    if (BOOKMARKED.has(aid)) {
      // 鍙栨秷鏀惰棌 ?闇€瑕佸厛鏌ュ嚭 bookmark id
      fetch('/api/v1/bookmarks?user_id=' + DEFAULT_USER)
        .then(function(r){ return r.json(); })
        .then(function(items){
          var bm = (items || []).find(function(b){ return b.article && b.article.id === aid; });
          if (bm) {
            return fetch('/api/v1/bookmarks/' + bm.id, { method: 'DELETE' });
          }
        })
        .then(function(){
          BOOKMARKED.delete(aid);
          target.textContent = '鈽?; target.style.color = '';
        })
        .catch(function(){});
    } else {
      fetch('/api/v1/bookmarks?article_id=' + aid, { method: 'POST' })
        .then(function(r){ return r.json(); })
        .then(function(data){
          BOOKMARKED.add(aid);
          target.textContent = '鈽?; target.style.color = '#f59e0b';
        })
        .catch(function(){});
    }
  });
})();
</script>"""


def _format_summary_cn(model, attr):
    """涓枃鎽樿鏍煎紡鍖?+ 棣栨璋冪敤娉ㄥ叆鏃ユ湡绛涢€夋爮 + 鏀惰棌鏄熸爣鎸夐挳"""
    admin_cls = ArticleAdmin
    inject = Markup("")
    if not getattr(admin_cls, "_filter_injected", True):
        admin_cls._filter_injected = True
        inject = Markup(_FILTER_BAR + _BOOKMARK_JS)

    # v2: 鏀惰棌鏄熸爣鎸夐挳 ?鐐圭┖蹇冣槅鍙樺疄蹇冣槄岃皟?/api/v1/bookmarks
    article_id = str(model.id)
    bookmark_btn = Markup(
        f'<span class="ap-bookmark" data-aid="{article_id}" '
        f'style="cursor:pointer;font-size:16px;margin-right:6px;user-select:none" '
        f'title="鏀惰棌/鍙栨秷鏀惰棌">鈽?/span>'
    )

    # v2: 璐ㄩ噺鍒嗗窘绔??鏀惧湪鎽樿宸︿晶岄鑹茬紪鐮佷竴鐩簡鐒?    score = model.quality_score
    if score is not None:
        s = float(score)
        if s >= 30:
            bg, emoji = "#d1fae5", "猸?
        elif s >= 20:
            bg, emoji = "#fef3c7", "鉁?
        else:
            bg, emoji = "#fee2e2", "鈻?
        score_badge = Markup(
            f'<span style="display:inline-block;background:{bg};color:#1e293b;'
            f'padding:1px 6px;border-radius:4px;font-size:11px;font-weight:700;'
            f'margin-right:4px" title="璐ㄩ噺鍒? {s:.0f}/40">{emoji} {s:.0f}</span>'
        )
    else:
        score_badge = Markup(
            '<span style="color:#cbd5e1;font-size:11px;margin-right:4px" '
            'title="鏈瘎鍒?>?/span>'
        )

    if model.summary_cn:
        content = Markup(
            f'<span style="color:#1e293b;font-weight:600" '
            f'title="{model.summary_cn}">'
            f'{model.summary_cn[:80]}{"? if len(model.summary_cn or "") > 80 else ""}'
            f'</span>'
        )
    elif model.title:
        # 濡傛灉娌℃湁涓枃鎽樿浣嗘枃绔犲凡鍏ュ簱屾樉绀鸿嫳囨爣棰樹綔涓哄崰浣?        title = model.title[:80] + ("? if len(model.title or "") > 80 else "")
        content = Markup(
            f'<span style="color:#94a3b8;font-style:italic" '
            f'title="鏆傛棤涓枃鎽樿 ?{model.title}">'
            f'{title}</span>'
        )
    else:
        content = Markup('<span style="color:#f59e0b">鈴?/span>')

    # 鍖呬竴灞傚鍣細inject 鍙湪棣栬鍑虹幇堢瓫閫夋爮+JS夛紝?div 鍖呰９闄愬闃叉孩鍑?    return Markup(
        f'<div style="max-width:340px;overflow:hidden">'
        f'{str(inject)}{str(bookmark_btn)}{str(score_badge)}{str(content)}'
        f'</div>'
    )


class ArticleAdmin(ModelView, model=Article):
    """囩珷 ?娴忚鍜岀鐞嗛噰闆嗗埌鐨勬墍鏈?AI 璧勮"""
    name = "囩珷"
    name_plural = "囩珷"
    icon = "fa-solid fa-newspaper"

    # 鍒楅『搴忥細涓枃鎽樿 ?閾炬帴 ?鍏抽敭璇??淇℃伅婧??璐ㄩ噺鍒??楂樿川閲??鍙戝竷鏃堕棿 ?閲囬泦鏃堕棿
    column_list = [
        Article.summary_cn, Article.url, Article.keywords,
        Article.source, Article.quality_score, Article.is_quality,
        Article.published_at, Article.fetched_at
    ]
    column_searchable_list = [Article.url]
    column_sortable_list = [
        Article.quality_score, Article.published_at,
        Article.fetched_at, Article.is_quality, Article.source_id
    ]
    column_default_sort = [(Article.published_at, True), (Article.quality_score, True)]

    can_create = False
    can_edit = False
    can_delete = True
    can_export = True
    export_types = ["csv", "json"]

    column_labels = {
        Article.summary_cn: "涓枃鎽樿",
        Article.url: "閾炬帴",
        Article.keywords: "鍏抽敭璇?,
        Article.source: "淇℃伅婧?,
        Article.quality_score: "璐ㄩ噺鍒?,
        Article.is_quality: "楂樿川閲?,
        Article.published_at: "鍙戝竷鏃堕棿",
        Article.fetched_at: "閲囬泦鏃堕棿",
    }

    # 鏍煎紡鍖栨樉绀?    column_formatters = {
        # 涓枃鎽樿 ?鏈€宸﹀垪岀矖浣擄紝鎮诞灞曠ず瀹屾暣鍐呭銆傞娆¤皟ㄦ敞鍏ョ瓫閫夋爮銆?        Article.summary_cn: _format_summary_cn,
        # 閾炬帴 ?鍙偣鍑伙紝绱壊屾孩鍑烘埅?        Article.url: lambda m, a: Markup(
            f'<a href="{m.url}" target="_blank" rel="noopener" '
            f'style="color:#6366f1;text-decoration:none;font-size:12px;'
            f'display:inline-block;max-width:220px;overflow:hidden;'
            f'text-overflow:ellipsis;white-space:nowrap;vertical-align:middle" '
            f'title="{m.url}">'
            f'{m.url[:55]}{"? if len(m.url or "") > 55 else ""}'
            f'</a>'
        ),
        # 鍏抽敭璇??鐏拌壊灏忔爣绛撅紝flex 瀹瑰櫒闄愬鑷姩鎹㈣
        Article.keywords: lambda m, a: Markup(
            '<div style="max-width:220px;display:flex;flex-wrap:wrap;gap:2px">'
            + "".join(
                f'<span style="background:#f1f5f9;color:#475569;padding:1px 5px;'
                f'border-radius:3px;font-size:11px;white-space:nowrap">{k}</span>'
                for k in (m.keywords or [])[:5]
            )
            + '</div>'
        ) if (m.keywords) else Markup('<span style="color:#cbd5e1">?/span>'),
        # 淇℃伅婧??鏄剧ず鍚嶇О
        Article.source: lambda m, a: Markup(
            f'<span style="color:#334155;font-size:13px">{m.source.name if m.source else "?}</span>'
        ) if m.source else Markup('<span style="color:#cbd5e1">?/span>'),
        # 璐ㄩ噺鍒??棰滆壊缂栫爜
        Article.quality_score: lambda m, a: (
            Markup(
                f'<span style="color:#059669;font-weight:700;font-size:14px">{m.quality_score:.0f}</span>'
            ) if float(m.quality_score or 0) >= 30
            else Markup(
                f'<span style="color:#d97706;font-weight:600;font-size:14px">{m.quality_score:.0f}</span>'
            ) if float(m.quality_score or 0) >= 20
            else Markup(
                f'<span style="color:#dc2626;font-size:13px">{m.quality_score:.0f}</span>'
            )
        ) if m.quality_score is not None else Markup(
            '<span style="color:#cbd5e1">?/span>'
        ),
        # 楂樿川閲忔爣璁?        Article.is_quality: lambda m, a: Markup(
            '<span style="color:#22c55e;font-weight:bold">鉁?/span>'
        ) if m.is_quality else Markup(
            '<span style="color:#9ca3af">?/span>'
        ),
        # 鍙戝竷鏃堕棿
        Article.published_at: lambda m, a: (
            m.published_at.strftime("%Y-%m-%d %H:%M") if m.published_at else "?
        ),
        # 閲囬泦鏃堕棿
        Article.fetched_at: lambda m, a: (
            m.fetched_at.strftime("%m-%d %H:%M") if m.fetched_at else "?
        ),
    }

    page_size = 10

    # ======================== 鏃ユ湡 + 淇℃伅婧愮瓫閫?========================

    def list_query(self, request: Request):
        """
        鍒楄〃鏌ヨ圫QLAdmin 鍐呴儴璋冪敤屼紶鍏?request 鍙傛暟夛細
          1. 鍙睍绀烘湁涓枃鎽樿鐨勬枃绔?          2. 榛樿鏄ㄦ棩鏁版嵁
          3. date/source 鍙傛暟浠?request 璇诲彇
        """
        query = select(Article)

        # 灞曠ず宸叉湁涓枃鎽樿 鎴?宸插畬鎴愯瘎鍒嗙殑囩珷堥伩鍏嶆湁璐ㄩ噺鍒嗕絾缂烘憳瑕佺殑囩珷涓嶅彲瑙侊級
        query = query.where(
            or_(Article.summary_cn.isnot(None), Article.quality_score.isnot(None))
        )

        # 閲嶇疆绛涢€夋爮娉ㄥ叆鏍囪
        self.__class__._filter_injected = False

        # 鏃ユ湡绛涢€夛紙榛樿鏄ㄥぉ?        date_param = request.query_params.get("date", "yesterday")
        today = date.today()

        if date_param == "yesterday":
            yesterday = today - timedelta(days=1)
            day_start = datetime(yesterday.year, yesterday.month, yesterday.day)
            day_end = day_start + timedelta(days=1)
            query = query.where(
                Article.published_at >= day_start,
                Article.published_at < day_end,
            )
        elif date_param == "past_month":
            ago = today - timedelta(days=30)
            query = query.where(
                Article.published_at >= datetime(ago.year, ago.month, ago.day)
            )
        elif date_param == "past_year":
            ago = today - timedelta(days=365)
            query = query.where(
                Article.published_at >= datetime(ago.year, ago.month, ago.day)
            )
        elif date_param.startswith("from_"):
            try:
                parts = date_param.replace("from_", "").split("_to_")
                if len(parts) == 2:
                    fd = datetime.strptime(parts[0], "%Y-%m-%d")
                    td = datetime.strptime(parts[1], "%Y-%m-%d") + timedelta(days=1)
                    query = query.where(
                        Article.published_at >= fd,
                        Article.published_at < td,
                    )
            except (ValueError, IndexError):
                pass

        # 淇℃伅婧愮瓫閫??浣跨敤 has() 閬垮厤涓?lazy="joined" 鐨?JOIN 鍐茬獊
        source_param = request.query_params.get("source", "")
        if source_param:
            from .models.source import Source as SrcModel
            query = query.where(Article.source.has(SrcModel.slug == source_param))

        # 榛樿鎺掑簭氱涓€鎸夊彂甯冩棩鏈熼檷搴忥紙鏈€板湪鍓嶏級岀浜屾寜璐ㄩ噺鍒嗛檷搴忥紙楂樺垎鍦ㄥ墠?        query = query.order_by(
            Article.published_at.desc(),
            Article.quality_score.desc(),
        )

        return query



# ======================== 璐ㄩ噺璇勫垎 ========================

class QualityScoreAdmin(ModelView, model=QualityScore):
    """璐ㄩ噺璇勫垎 ?鏌ョ湅 LLM 瀵瑰悇囩珷鐨勮瘎鍒嗘槑缁?""
    name = "璐ㄩ噺璇勫垎"
    name_plural = "璐ㄩ噺璇勫垎"
    icon = "fa-solid fa-star"

    column_list = [
        QualityScore.article, QualityScore.timeliness,
        QualityScore.density, QualityScore.usefulness,
        QualityScore.novelty, QualityScore.total_score, QualityScore.scored_at
    ]
    column_sortable_list = [
        QualityScore.total_score, QualityScore.timeliness,
        QualityScore.density, QualityScore.usefulness,
        QualityScore.novelty, QualityScore.scored_at
    ]
    column_default_sort = [(QualityScore.total_score, True)]

    can_create = False
    can_edit = False
    can_delete = True
    can_export = True

    column_labels = {
        QualityScore.article: "囩珷",
        QualityScore.timeliness: "鏃舵晥鎬?,
        QualityScore.density: "淇℃伅瀵嗗害",
        QualityScore.usefulness: "瀹炵敤鎬?,
        QualityScore.novelty: "伴搴?,
        QualityScore.total_score: "鎬诲垎",
        QualityScore.keywords: "鍏抽敭璇?,
        QualityScore.categories: "鍒嗙被",
        QualityScore.scored_at: "璇勫垎鏃堕棿",
    }


# ======================== 鏃ユ姤绠＄悊 ========================

class DailyReportAdmin(ModelView, model=DailyReport):
    """鏃ユ姤 ?鏌ョ湅鍜屽巻鍙叉棩鎶?""
    name = "鏃ユ姤"
    name_plural = "鏃ユ姤"
    icon = "fa-solid fa-calendar-day"

    column_list = [
        DailyReport.report_date, DailyReport.title,
        DailyReport.content, DailyReport.article_count, DailyReport.generated_at
    ]
    column_searchable_list = [DailyReport.title]
    column_sortable_list = [DailyReport.report_date, DailyReport.article_count]
    column_default_sort = [(DailyReport.report_date, True)]

    form_columns = [DailyReport.report_date, DailyReport.title, DailyReport.content]

    can_create = False   # 鏃ユ姤卞畾鏃朵换鍔¤嚜鍔ㄧ敓鎴?    can_edit = False     # 涓嶅厑璁告墜鍔ㄧ紪杈戯紙鍙垹闄ゅ悗閲嶆柊熸垚?    can_delete = True
    can_export = False

    column_labels = {
        DailyReport.report_date: "鏃ユ湡",
        DailyReport.title: "鏍囬",
        DailyReport.content: "姝ｆ枃棰勮",
        DailyReport.article_count: "囩珷鏁?,
        DailyReport.generated_at: "熸垚鏃堕棿",
    }

    column_formatters = {
        DailyReport.title: lambda m, a: Markup(
            f'<a href="/api/v1/admin/report/{m.id}" target="_blank" rel="noopener" '
            f'style="color:#1e293b;font-weight:600;text-decoration:none" '
            f'title="鍦ㄦ柊鏍囩椤垫煡鐪嬫帓鐗堝悗鐨勬棩鎶?>'
            f'摉 {m.title}</a>'
        ),
        DailyReport.content: lambda m, a: Markup(
            f'<span style="color:#64748b;font-size:12px;line-height:1.5;'
            f'display:-webkit-box;-webkit-line-clamp:3;-webkit-box-orient:vertical;'
            f'overflow:hidden;max-width:400px" '
            f'title="{m.content[:200] if m.content else ""}">'
            f'{m.content[:150] if m.content else "?}{"? if m.content and len(m.content) > 150 else ""}'
            f'</span>'
        ) if m.content else Markup('<span style="color:#cbd5e1">?/span>'),
    }


# ======================== 鏀惰棌绠＄悊 ========================

class BookmarkAdmin(ModelView, model=Bookmark):
    """鏀惰棌 ?绠＄悊ㄦ埛鏀惰棌"""
    name = "鏀惰棌"
    name_plural = "鏀惰棌"
    icon = "fa-solid fa-bookmark"

    column_list = [
        Bookmark.user_id, Bookmark.article_id, Bookmark.created_at
    ]
    column_sortable_list = [Bookmark.created_at]
    column_default_sort = [(Bookmark.created_at, True)]

    can_create = False
    can_edit = False
    can_delete = True

    column_labels = {
        Bookmark.user_id: "ㄦ埛",
        Bookmark.article_id: "囩珷",
        Bookmark.created_at: "鏀惰棌鏃堕棿",
    }


# ======================== ㄦ埛绠＄悊 ========================

class UserAdmin(ModelView, model=User):
    """ㄦ埛 ?V1 鍙湁榛樿ㄦ埛"""
    name = "ㄦ埛"
    name_plural = "ㄦ埛"
    icon = "fa-solid fa-user"

    column_list = [User.username, User.email, User.is_active, User.created_at]
    column_searchable_list = [User.username]

    can_create = True
    can_edit = True
    can_delete = True

    column_labels = {
        User.username: "ㄦ埛鍚?,
        User.email: "閭",
        User.is_active: "鍚敤",
        User.created_at: "娉ㄥ唽鏃堕棿",
    }


# ======================== Bug 淇璁板綍 ========================


class BugFixAdmin(ModelView, model=BugFix):
    """Bug 淇璁板綍 ?辩郴缁熻嚜鍔ㄧ敓鎴愶紝杩借釜鎵€鏈?bug 鐨勫彂鐜般€佸垎鏋愬拰淇杩囩▼"""
    name = "Bug 淇"
    name_plural = "Bug 淇璁板綍"
    icon = "fa-solid fa-bug"

    column_list = [
        BugFix.title, BugFix.severity, BugFix.status,
        BugFix.fix_summary, BugFix.files_changed,
        BugFix.fixed_by, BugFix.created_at, BugFix.fixed_at
    ]
    column_searchable_list = [BugFix.title, BugFix.fix_summary, BugFix.description]
    column_sortable_list = [
        BugFix.severity, BugFix.status, BugFix.created_at, BugFix.fixed_at
    ]
    column_default_sort = [(BugFix.created_at, True)]

    form_columns = [
        BugFix.title, BugFix.severity, BugFix.status,
        BugFix.description, BugFix.root_cause, BugFix.fix_summary,
        BugFix.solution, BugFix.files_changed, BugFix.related_issue,
        BugFix.fixed_by, BugFix.fixed_at
    ]

    # v2: Bug 淇璁板綍辩郴缁熻嚜鍔ㄧ敓鎴愶紝涓嶅紑鏀炬墜鍔ㄥ鍒犳敼
    can_create = False
    can_edit = False
    can_delete = False
    can_export = True

    column_labels = {
        BugFix.title: "Bug 鎻忚堪",
        BugFix.severity: "涓ラ噸绋嬪害",
        BugFix.status: "鐘舵€?,
        BugFix.description: "鍘熷鎻忚堪",
        BugFix.root_cause: "鏍瑰洜",
        BugFix.fix_summary: "AI 淇鎽樿",
        BugFix.solution: "瑙ｅ喅规",
        BugFix.files_changed: "淇敼囦欢",
        BugFix.related_issue: "鍏宠仈 Issue",
        BugFix.fixed_by: "淇浜?,
        BugFix.created_at: "鍙戠幇鏃堕棿",
        BugFix.fixed_at: "淇鏃堕棿",
        BugFix.updated_at: "鏇存柊鏃堕棿",
    }

    # 涓ラ噸绋嬪害鏍囩棰滆壊
    column_formatters = {
        BugFix.severity: lambda m, a: Markup(
            '<span style="color:#fff;background:#dc2626;padding:1px 8px;'
            'border-radius:4px;font-size:12px;font-weight:bold">涓ラ噸</span>'
        ) if m.severity == "critical" else Markup(
            '<span style="color:#fff;background:#f59e0b;padding:1px 8px;'
            'border-radius:4px;font-size:12px;font-weight:bold">閲嶈</span>'
        ) if m.severity == "major" else Markup(
            '<span style="color:#334155;background:#e2e8f0;padding:1px 8px;'
            'border-radius:4px;font-size:12px">杞诲井</span>'
        ),
        BugFix.status: lambda m, a: Markup(
            '<span style="color:#065f46;background:#d1fae5;padding:1px 8px;'
            'border-radius:4px;font-size:12px">鉁?宸蹭慨澶?/span>'
        ) if m.status == "fixed" else Markup(
            '<span style="color:#92400e;background:#fef3c7;padding:1px 8px;'
            'border-radius:4px;font-size:12px">敡 淇涓?/span>'
        ) if m.status == "in_progress" else Markup(
            '<span style="color:#991b1b;background:#fee2e2;padding:1px 8px;'
            'border-radius:4px;font-size:12px">鉂?寰呬慨澶?/span>'
        ) if m.status == "open" else Markup(
            '<span style="color:#64748b;background:#f1f5f9;padding:1px 8px;'
            'border-radius:4px;font-size:12px">?/span>'
        ),
    }

    page_size = 15


# ======================== v2 绯荤粺閰嶇疆 ========================

class ConfigAdmin(ModelView, model=SystemConfig):
    """绯荤粺閰嶇疆 ?杩愯鏃跺姩鎬佷慨鏀瑰弬鏁帮紝瑕嗙洊 .env 榛樿鍊?""
    name = "绯荤粺閰嶇疆"
    name_plural = "绯荤粺閰嶇疆"
    icon = "fa-solid fa-sliders"

    column_list = [
        SystemConfig.key, SystemConfig.value,
        SystemConfig.description, SystemConfig.updated_at
    ]
    column_searchable_list = [SystemConfig.key, SystemConfig.description]
    column_sortable_list = [SystemConfig.key, SystemConfig.updated_at]
    column_default_sort = [(SystemConfig.key, False)]

    form_columns = [
        SystemConfig.key, SystemConfig.value, SystemConfig.description
    ]

    can_create = True
    can_edit = True
    can_delete = True

    column_labels = {
        SystemConfig.key: "閰嶇疆閿?,
        SystemConfig.value: "閰嶇疆鍊?,
        SystemConfig.description: "璇存槑",
        SystemConfig.updated_at: "鏇存柊鏃堕棿",
    }


# ======================== 鍒濆鍖栧嚱鏁?========================

def setup_admin(app):
    """
    娉ㄥ唽 SQLAdmin 鍒?FastAPI 搴旂敤

    鍦?main.py 鐨?lifespan 涓皟ㄦ鍑芥暟屽皢绠＄悊鍚庡彴鎸傝浇鍒?/admin銆?
    鍙傛暟?      app: FastAPI 搴旂敤瀹炰緥

    杩斿洖?      Admin 瀹炰緥堝彲ㄤ簬鍚庣画鍔ㄦ€佹坊鍔?View?    """
    # 鍒涘缓 Admin 瀹炰緥屼紶鍏?engine 鍜岃璇佸悗绔?    admin = Admin(
        app=app,
        engine=engine,
        title="OneKnows Admin",
        base_url="/admin",
        authentication_backend=AdminAuth(secret_key=settings.APP_NAME + "-secret"),
        # Tabler UI 鐨偆
        # logo_url="https://example.com/logo.png",  # 鍚庣画鍙姞 Logo
    )

    # 娉ㄥ唽鎵€鏈?ModelView ?椤哄簭鍗充晶杈规爮椤哄簭
    admin.add_view(ArticleAdmin)
    admin.add_view(QualityScoreAdmin)
    admin.add_view(SourceAdmin)
    admin.add_view(ConfigAdmin)
    admin.add_view(DailyReportAdmin)
    admin.add_view(BookmarkAdmin)
    admin.add_view(BugFixAdmin)
    admin.add_view(UserAdmin)

    return admin
