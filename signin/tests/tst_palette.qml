import QtQuick
import QtTest
import org.slate.signin
import "Setup.js" as Setup

TestCase {
    id: test
    name: "Palette"
    width: 640
    height: 360
    when: windowShown
    // a TestCase is hidden by default, and so is everything made in it
    visible: true

    function initTestCase() {
        Setup.assets(SlatePalette)
    }

    function cleanup() {
        SlatePalette.highContrast = false
        SlatePalette.largerText = false
    }

    function test_colours() {
        verify(Qt.colorEqual(SlatePalette.text, "#f0f1f1"))
        verify(Qt.colorEqual(SlatePalette.textSecondary, "#b4b4b5"))
        verify(Qt.colorEqual(SlatePalette.accent, "#666b77"))
        verify(Qt.colorEqual(SlatePalette.glow, SlatePalette.accent))
        verify(Qt.colorEqual(SlatePalette.error, "#ff7a9a"))
        compare(SlatePalette.lockTint, 0.45)
        compare(SlatePalette.signInTint, 0.62)
    }

    function test_high_contrast() {
        SlatePalette.highContrast = true
        verify(Qt.colorEqual(SlatePalette.text, "#ffffff"))
        verify(Qt.colorEqual(SlatePalette.focus, "#ffd400"))
        compare(SlatePalette.focusWidth, 3)
    }

    function test_larger_text() {
        compare(SlatePalette.textScale, 1.0)
        SlatePalette.largerText = true
        compare(SlatePalette.textScale, 1.25)
    }

    function test_pictures() {
        verify(SlatePalette.icon("power").toString().match(/assets\/signin\/icons\/power\.svg$/))
        verify(SlatePalette.defaultPicture(1080).toString().match(/1920x1080\.png$/))
        verify(SlatePalette.defaultPicture(2160).toString().match(/3840x2160\.png$/))
        verify(SlatePalette.defaultBlurred(1080).toString().match(/slate-night-blur-1920\.jpg$/))
        verify(SlatePalette.isDefaultPicture(SlatePalette.defaultPicture(1080)))
        verify(!SlatePalette.isDefaultPicture("file:///tmp/other.png"))
    }

    Component {
        id: backdropComponent
        Backdrop {
            width: 640
            height: 360
        }
    }

    // the software scene graph draws no blur: the pre-blurred picture of
    // the default wallpaper stands in, or a stronger tint
    function test_backdrop_software_fallback() {
        var b = createTemporaryObject(backdropComponent, test)
        verify(b)
        if (!b.software) {
            // with a GPU the blur is drawn live
            verify(!b.usesBlurEffect)
            b.blurred = true
            verify(b.usesBlurEffect)
            verify(!b.usesPreblurred)
            return
        }
        verify(!b.usesPreblurred)
        b.blurred = true
        tryCompare(b, "usesPreblurred", true)
        b.source = Qt.resolvedUrl("../../assets/signin/face-512.png")
        compare(b.blurredSource.toString(), "")
        verify(!b.usesPreblurred)
    }

    Component {
        id: pictureComponent
        UserPicture {}
    }

    function test_user_picture_fallback() {
        var p = createTemporaryObject(pictureComponent, test)
        compare(p.shown, SlatePalette.defaultFace)
        p.source = "file:///nonexistent/face.png"
        tryCompare(p, "shown", SlatePalette.defaultFace)
        var other = Qt.resolvedUrl("../../assets/signin/face-256.png")
        p.source = other
        tryVerify(function () { return p.shown.toString() === other.toString() })
        compare(p.ring, true)
        p.size = 40
        compare(p.ring, false)
        compare(p.glow, false)
    }
}
