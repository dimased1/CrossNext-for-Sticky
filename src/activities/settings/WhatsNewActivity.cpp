#include "WhatsNewActivity.h"

#include <GfxRenderer.h>
#include <I18n.h>

#include "CrossPointSettings.h"
#include "CrossPointState.h"
#include "MappedInputManager.h"
#include "apps_local/ui/PixelMenuTheme.h"
#include "components/UITheme.h"

namespace fui = freeink::ui;

namespace {
// What's New opens on the first boot after an update, before the App Store has
// fetched the Vietnamese pack (English is the only built-in language), so it
// also follows the saved language. Its strings are literals, not pack text.
bool isViText() {
  return I18N.getLanguage() == Language::VI ||
         (!I18N.hasLanguagePack() && SETTINGS.language == static_cast<uint8_t>(Language::VI));
}
}  // namespace

WhatsNewActivity::WhatsNewActivity(GfxRenderer& renderer, MappedInputManager& mappedInput)
    : UiListActivity("WhatsNew", renderer, mappedInput, false, true) {}

const char* WhatsNewActivity::headerTitle() const {
  return isViText() ? "Có gì mới (v" CROSSPOINT_VERSION ")" : "What's New (v" CROSSPOINT_VERSION ")";
}

void WhatsNewActivity::onEnter() {
  UiListActivity::onEnter();
  const bool isVi = isViText();

  if (isVi) {
    rowLabels_[0] = "1. Nút Tải tất cả trên App Store";
    rowSubtitles_[0] = "Nút Tải tất cả ở đáy App Store, tải toàn bộ app/game chỉ với 1 chạm";

    rowLabels_[1] = "2. Bộ icon riêng không trùng cho mọi App & Game";
    rowSubtitles_[1] = "50 icon đơn sắc mới cho Shelf & PocketPlay, hiện đầy đủ icon trên App Store";

    rowLabels_[2] = "3. Nhiệt độ & độ ẩm SHT40 trong Quick Settings";
    rowSubtitles_[2] = "Hiển thị trực tiếp thông số °C · % ở góc dưới bảng Quick Settings";

    rowLabels_[3] = "4. Đầy đủ 22 App & Game MIT mới (v2.0.11)";
    rowSubtitles_[3] = "Castle Duel, Sticky Lotus, Handwriting Pad, Geometry Tutor, Weather, Bus ETA...";

    rowLabels_[4] = "5. Cập nhật module sau nâng cấp";
    rowSubtitles_[4] = "Vào Home hoặc App Store bấm Tải tất cả để đồng bộ ứng dụng qua Wi-Fi";

    rowLabels_[5] = "Đóng & tiếp tục sử dụng";
    rowSubtitles_[5] = "Chạm hoặc bấm Confirm để vào trang chủ";
  } else {
    rowLabels_[0] = "1. Download All button in App Store";
    rowSubtitles_[0] = "One-tap Download all button at the bottom for Games, Apps & Resources";

    rowLabels_[1] = "2. Unique icons across Shelf & App Store";
    rowSubtitles_[1] = "50 bespoke 1-bit icons with zero duplicates and full App Store icon previews";

    rowLabels_[2] = "3. SHT40 climate readout in Quick Settings";
    rowSubtitles_[2] = "Live temperature & humidity shown in Quick Settings footer";

    rowLabels_[3] = "4. Includes all 22 MIT Playground & PocketPlay ports";
    rowSubtitles_[3] = "Castle Duel, Sticky Lotus, Handwriting Pad, Geometry Tutor, Weather, Bus ETA...";

    rowLabels_[4] = "5. Sync modules after OTA update";
    rowSubtitles_[4] = "Open Home/App Store and tap Download all to fetch matching modules over Wi-Fi";

    rowLabels_[5] = "Done & continue";
    rowSubtitles_[5] = "Tap or press Confirm to enter Home screen";
  }

  for (int i = 0; i < ITEM_COUNT; i++) {
    rowItems_[i].label = rowLabels_[i].c_str();
    rowItems_[i].subtitle = rowSubtitles_[i].c_str();
    rowItems_[i].actionValue = static_cast<int16_t>(i);
    rowItems_[i].labelBold = (i == ITEM_COUNT - 1);
  }
}

void WhatsNewActivity::buildScreen(UiScreen& screen) {
  pixelui::FontScope fonts(uiTarget, renderer, isViText() || I18N.getLanguage() != Language::EN);
  useCompactSettingsRows();
  const auto& metrics = UITheme::getInstance().getMetrics();
  pixelui::begin(screen, mappedInput.hasTouch() ? 0 : metrics.buttonHintsHeight);

  fui::ListProps props;
  props.items = rowItems_;
  props.count = ITEM_COUNT;
  props.action = ACTION_ROW;
  props.inputMask = fui::InputTouch;
  props.valueInset = 8;
  props.labelText = screen.theme().smallText;
  props.labelText.maxLines = 1;
  syncListViewport(screen, props);
  pixelui::list(screen, props);
}

void WhatsNewActivity::activateIndex(int) {
  dismiss();
}

void WhatsNewActivity::onBackButton() {
  dismiss();
}

void WhatsNewActivity::dismiss() {
  APP_STATE.lastSeenVersion = CROSSPOINT_VERSION;
  APP_STATE.saveToFile();
  finish();
}
