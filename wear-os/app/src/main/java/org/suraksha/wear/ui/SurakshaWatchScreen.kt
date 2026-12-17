package org.suraksha.wear.ui

import androidx.compose.foundation.background
import androidx.compose.foundation.layout.Arrangement
import androidx.compose.foundation.layout.Box
import androidx.compose.foundation.layout.Column
import androidx.compose.foundation.layout.Row
import androidx.compose.foundation.layout.Spacer
import androidx.compose.foundation.layout.fillMaxSize
import androidx.compose.foundation.layout.fillMaxWidth
import androidx.compose.foundation.layout.height
import androidx.compose.foundation.layout.padding
import androidx.compose.foundation.layout.size
import androidx.compose.foundation.rememberScrollState
import androidx.compose.foundation.verticalScroll
import androidx.compose.runtime.Composable
import androidx.compose.runtime.getValue
import androidx.compose.runtime.mutableStateOf
import androidx.compose.runtime.remember
import androidx.compose.runtime.setValue
import androidx.compose.ui.Alignment
import androidx.compose.ui.Modifier
import androidx.compose.ui.graphics.Brush
import androidx.compose.ui.graphics.Color
import androidx.compose.ui.text.font.FontWeight
import androidx.compose.ui.text.style.TextAlign
import androidx.compose.ui.unit.dp
import androidx.compose.ui.unit.sp
import androidx.wear.compose.material.Button
import androidx.wear.compose.material.ButtonDefaults
import androidx.wear.compose.material.MaterialTheme
import androidx.wear.compose.material.Text
import androidx.wear.compose.material.TimeText
import org.suraksha.wear.suraksha.SurakshaState

/**
 * Amma's watch face. She glances at it, she does not study it: one mark for what is happening, one
 * line of words, one large action. On a fall the whole face turns red so it reads from arm's length.
 */
@Composable
fun SurakshaWatchScreen(
    state: SurakshaState,
    onTalk: () -> Unit,
    onAccept: () -> Unit,
    onDecline: () -> Unit,
    onHear: () -> Unit,
    onHelp: () -> Unit,
    onOkay: () -> Unit,
    onPractiseFall: () -> Unit,
) {
    var reading by remember { mutableStateOf(false) }
    val alarm = state.fallAlert
    if (reading) {
        TranscriptScreen(lines = state.transcript, alarm = alarm, onClose = { reading = false })
        return
    }
    val mark = when {
        alarm -> WatchMark.ALARM
        state.thinking -> WatchMark.MEASURING
        state.playing -> WatchMark.SPEAKING
        else -> WatchMark.QUIET
    }

    Box(
        modifier = Modifier
            .fillMaxSize()
            .background(
                Brush.verticalGradient(
                    if (alarm) listOf(Color(0xFF2A0D10), Color(0xFF120508))
                    else listOf(Color(0xFF0C1926), Color(0xFF070D14))
                )
            )
    ) {
        TimeText()
        // A round 396px screen cannot show every control at once, so the face scrolls.
        Column(
            modifier = Modifier
                .fillMaxSize()
                .verticalScroll(rememberScrollState())
                .padding(horizontal = 16.dp, vertical = 30.dp),
            verticalArrangement = Arrangement.Center,
            horizontalAlignment = Alignment.CenterHorizontally,
        ) {
            SurakshaMark(mark = mark)
            Spacer(modifier = Modifier.height(8.dp))
            Text(
                text = state.status,
                style = MaterialTheme.typography.body2,
                color = if (alarm) Color(0xFFFECACA) else SurakshaColors.InkSoft,
                textAlign = TextAlign.Center,
                maxLines = 2,
            )
            if (state.line.isNotBlank()) {
                Spacer(modifier = Modifier.height(8.dp))
                SpokenLine(line = state.line, index = state.lineIndex, alarm = alarm)
            } else if (state.paired && !alarm) {
                Spacer(modifier = Modifier.height(4.dp))
                Text(text = Words.ARMED.text, fontSize = 11.sp, color = SurakshaColors.InkFaint, textAlign = TextAlign.Center)
            }
            Spacer(modifier = Modifier.height(14.dp))

            when {
                alarm -> {
                    PrimaryAction(Words.OKAY.text, SurakshaColors.Green, !state.thinking, onOkay)
                    Spacer(modifier = Modifier.height(8.dp))
                    PrimaryAction(Words.HELP.text, SurakshaColors.Red, !state.thinking, onHelp)
                }
                state.offer != null -> {
                    PrimaryAction(state.offer.label, SurakshaColors.TealDim, !state.thinking, onAccept)
                    Spacer(modifier = Modifier.height(8.dp))
                    PrimaryAction(Words.NO.text, Color(0xFF24364A), !state.thinking, onDecline, SurakshaColors.Ink)
                }
                else -> PrimaryAction(Words.TALK.text, SurakshaColors.TealDim, !state.thinking, onTalk)
            }
            if (!alarm && state.helpOffered) {
                Spacer(modifier = Modifier.height(8.dp))
                PrimaryAction(Words.HELP.text, SurakshaColors.Red, !state.thinking, onHelp)
            }
            if (state.voiceNoteId != null) {
                Spacer(modifier = Modifier.height(8.dp))
                PrimaryAction(Words.HEAR.text, SurakshaColors.Amber, !state.playing, onHear)
            }
            Spacer(modifier = Modifier.height(10.dp))

            Row(
                modifier = Modifier.fillMaxWidth(),
                horizontalArrangement = Arrangement.spacedBy(8.dp, Alignment.CenterHorizontally),
            ) {
                if (state.transcript.isNotEmpty()) {
                    SecondaryAction(Words.READ.text, MiniKind.READ, SurakshaColors.TealDim) { reading = true }
                }
                if (alarm) {
                    SecondaryAction(Words.TALK.text, MiniKind.SEND, SurakshaColors.Ink, onTalk)
                } else if (state.paired) {
                    SecondaryAction(Words.FALL.text, MiniKind.FALL, SurakshaColors.Red, onPractiseFall)
                }
            }
        }
    }
}

/** A wide action her thumb lands on without aiming. */
@Composable
private fun PrimaryAction(
    label: String,
    color: Color,
    enabled: Boolean,
    onClick: () -> Unit,
    ink: Color = Color(0xFF06131A),
) {
    Button(
        onClick = onClick,
        enabled = enabled,
        colors = ButtonDefaults.buttonColors(
            backgroundColor = color,
            contentColor = ink,
            disabledBackgroundColor = Color(0xFF16202C),
            disabledContentColor = SurakshaColors.InkFaint,
        ),
        modifier = Modifier
            .fillMaxWidth()
            .height(46.dp),
    ) {
        Text(text = label, fontSize = 15.sp, fontWeight = FontWeight.SemiBold, textAlign = TextAlign.Center, maxLines = 1)
    }
}

/** Small round controls with their label underneath, so nothing depends on recognising a symbol. */
@Composable
private fun SecondaryAction(label: String, kind: MiniKind, tint: Color, onClick: () -> Unit) {
    Column(horizontalAlignment = Alignment.CenterHorizontally) {
        Button(
            onClick = onClick,
            colors = ButtonDefaults.buttonColors(backgroundColor = Color(0xFF172433), contentColor = tint),
            modifier = Modifier.size(44.dp),
        ) {
            MiniGlyph(kind = kind, color = tint, size = 18)
        }
        Spacer(modifier = Modifier.height(3.dp))
        Text(text = label, fontSize = 10.sp, color = SurakshaColors.InkFaint)
    }
}
