export type LessonScene = {
  visual: string;
  stage: number;
  kicker: string;
  heading: string;
  narration: string;
};

const INSTRUCTION = /only what you supplied|walk through|leave out any number|your note says|plain explanation, then stop|production instruction|do not narrate|only what you can point to/i;

export function instructionLeak(text: string) {
  return INSTRUCTION.test(text);
}

function beat(visual: string, stage: number, kicker: string, heading: string, narration: string): LessonScene {
  return { visual, stage, kicker, heading, narration };
}

export function lessonForTopic(topic: string): LessonScene[] | null {
  const text = topic.toLowerCase();
  if (/shadow/.test(text) && /weather|prove/.test(text)) return shadowLimit();
  if (/shadow/.test(text) || (/sun|lamp|light/.test(text) && /lower|longer|shadow/.test(text))) return shadowLesson();
  if (/spoon/.test(text) && /prove|temperature/.test(text)) return spoonLimit();
  if (/spoon/.test(text) || (/metal/.test(text) && /cold/.test(text))) return spoonLesson();
  if (/kettle|lid|boil/.test(text) && /prove|claim/.test(text)) return kettleLimit();
  if (/kettle|lid/.test(text) && /rattl|steam|boil|lid/.test(text)) return kettleLesson();
  if (/window|draft/.test(text)) return windowLesson();
  if (/glass|fog/.test(text)) return glassLesson();
  if (/road|rain/.test(text)) return roadLesson();
  if (/pump/.test(text)) return pumpLesson();
  if (/sky/.test(text) && /blue/.test(text)) return skyLesson();
  if (/\bice\b/.test(text) && /float/.test(text)) return iceLesson();
  if (/mirror|reflection/.test(text)) return mirrorLesson();
  if (/thunder|lightning/.test(text)) return stormLesson();
  if (/breath/.test(text)) return breathLesson();
  return null;
}

function shadowLesson(): LessonScene[] {
  return [
    beat("shadow", 0, "light", "A high sun", "When the sun is high, its light falls almost straight down onto this post."),
    beat("shadow", 1, "light", "A short shadow", "The post blocks that light, so only a short shadow sits on the ground beside it."),
    beat("shadow", 2, "light", "The sun drops", "As the sun moves lower, the same light reaches the post from the side."),
    beat("shadow", 3, "light", "The shadow stretches", "The blocked light now lands farther along the ground, and the shadow grows longer."),
    beat("shadow", 4, "light", "It is the angle", "A lower light means a longer shadow. The post did not grow. The angle of the light changed."),
  ];
}

function shadowLimit(): LessonScene[] {
  return [
    beat("shadow", 1, "light", "A long shadow", "A long shadow tells you the light is coming in low."),
    beat("shadow", 2, "light", "The sun is low", "That happens in the morning and again late in the day, whenever the sun is near the horizon."),
    beat("shadow", 4, "light", "The angle", "The length comes from the angle between the light and the object, not from the weather forecast."),
    beat("shadow", 3, "light", "Not a forecast", "One shadow cannot tell you whether rain is coming. It only shows where the light is blocked."),
    beat("shadow", 0, "light", "Check the light", "Look at the light source before you read the shadow as news about the sky."),
  ];
}

function kettleLesson(): LessonScene[] {
  return [
    beat("kettle", 0, "heat", "The lid is quiet", "A kettle lid stays quiet while the water is only warming."),
    beat("kettle", 1, "heat", "Steam needs room", "As water becomes steam, the vapor needs more room than the liquid did."),
    beat("kettle", 2, "heat", "Pressure builds", "That steam presses upward on the lid because the spout and the rim cannot let it all out at once."),
    beat("kettle", 3, "heat", "The lid lifts", "The lid lifts a little, a gap opens, and some vapor escapes."),
    beat("kettle", 4, "heat", "The rattle", "Each rattle is the lid lifting and settling as that steam gets out."),
  ];
}

function kettleLimit(): LessonScene[] {
  return [
    beat("kettle", 1, "heat", "Steam is escaping", "The rattle means steam is pushing the lid and escaping."),
    beat("kettle", 2, "heat", "One sound", "That sound does not measure the temperature of every drop in the kettle."),
    beat("kettle", 3, "heat", "A gap, not a number", "You can see that a gap opened. You cannot hear the exact heat of the water."),
    beat("kettle", 0, "heat", "The claim stops", "A boiling claim needs more than the lid. The sound alone is not the whole pot."),
    beat("kettle", 4, "heat", "What you can say", "Say that steam found a way out. Stop before you invent a temperature."),
  ];
}

function spoonLesson(): LessonScene[] {
  return [
    beat("spoon", 0, "heat", "Same room", "A metal spoon and a wooden spoon can sit in the same room."),
    beat("spoon", 1, "heat", "Your hand is warmer", "Your skin is warmer than the room, so heat flows from your hand into whatever you touch."),
    beat("spoon", 2, "heat", "Metal carries heat", "Metal carries that heat away from your skin faster than wood does."),
    beat("spoon", 3, "heat", "Wood holds it", "Wood keeps the heat near your fingers, so it does not feel as cold."),
    beat("spoon", 4, "heat", "Faster heat flow", "The metal feels colder because it pulls heat from your hand more quickly, not because it is a colder object."),
  ];
}

function spoonLimit(): LessonScene[] {
  return [
    beat("spoon", 0, "heat", "The feel", "A spoon can feel cold without being colder than the table it rests on."),
    beat("spoon", 2, "heat", "Heat leaves the skin", "The feeling is heat leaving your skin, and metal takes that heat faster."),
    beat("spoon", 1, "heat", "Not a thermometer", "Your fingers are not measuring the spoon's temperature. They are noticing the flow."),
    beat("spoon", 3, "heat", "Wood feels milder", "Wood feels milder because it conducts heat more slowly."),
    beat("spoon", 4, "heat", "Stop at the flow", "The feel proves a difference in heat flow. It does not prove a different temperature."),
  ];
}

function glassLesson(): LessonScene[] {
  return [
    beat("glass", 0, "water", "A clear glass", "A cold glass in a warm room starts out clear."),
    beat("glass", 1, "water", "Warm air holds water", "The air around it carries invisible water vapor."),
    beat("glass", 2, "water", "The glass is cold", "That vapor touches the cold surface and cools down."),
    beat("glass", 3, "water", "Drops appear", "Some of the vapor becomes tiny liquid drops on the outside of the glass."),
    beat("glass", 4, "water", "The fog", "Those drops scatter light, so the outside looks foggy. The drink did not leak through."),
  ];
}

function roadLesson(): LessonScene[] {
  return [
    beat("road", 0, "water", "A shiny road", "A wet road can shine even after the rain has stopped."),
    beat("road", 1, "water", "A thin film", "A film of water on the road acts like a dark mirror."),
    beat("road", 2, "light", "Light bounces", "Street lights and the sky bounce off that film and reach your eyes."),
    beat("road", 3, "water", "Falling rain", "Rain that is still falling is drops in the air, not the shine on the ground."),
    beat("road", 4, "water", "Two different things", "A reflection on the road shows water on the surface. It does not, by itself, show that rain is still coming down."),
  ];
}

function windowLesson(): LessonScene[] {
  return [
    beat("window", 0, "motion", "A loose frame", "A loose window can rattle when the air outside starts to move."),
    beat("window", 1, "motion", "The wind pushes", "The moving air pushes on the frame, then lets go."),
    beat("window", 2, "motion", "The frame moves", "That push makes the loose frame shift against its stop."),
    beat("window", 3, "sound", "The rattle", "The rattle is the frame hitting the stop, not the whole room shaking."),
    beat("window", 4, "motion", "One opening", "One draft at a window does not tell you the temperature of every room in the house."),
  ];
}

function pumpLesson(): LessonScene[] {
  return [
    beat("pump", 0, "heat", "Air in the pump", "A bicycle pump holds a pocket of air."),
    beat("pump", 1, "heat", "The piston moves", "Pushing the piston squeezes that air into a smaller space."),
    beat("pump", 2, "heat", "The squeeze", "Squeezing air makes its molecules hit each other and the walls more often."),
    beat("pump", 3, "heat", "It warms", "Those harder, faster collisions are heat, so the compressed air warms up."),
    beat("pump", 4, "heat", "The warm barrel", "The pump feels warm because the air inside was compressed, not because a flame was added."),
  ];
}

function skyLesson(): LessonScene[] {
  return [
    beat("sky", 0, "sky", "Not painted blue", "The sky is not blue because space is painted blue."),
    beat("sky", 1, "light", "Sunlight is mixed", "Sunlight is a mix of colors."),
    beat("sky", 2, "sky", "Air scatters blue", "Air scatters the shorter blue light more than the longer red light."),
    beat("sky", 3, "sky", "Away from the sun", "When you look away from the sun, you mostly see that scattered blue light."),
    beat("sky", 4, "light", "Spread sunlight", "The blue is sunlight the air has spread across the sky."),
  ];
}

function iceLesson(): LessonScene[] {
  return [
    beat("ice", 0, "water", "Ice stays up", "Ice stays on top of liquid water."),
    beat("ice", 1, "water", "An open structure", "When water freezes, its molecules lock into an open structure."),
    beat("ice", 2, "water", "More room", "That structure takes up more room than the same water did as a liquid."),
    beat("ice", 3, "water", "Lighter for its size", "The solid is lighter for its size than the liquid, so it rises."),
    beat("ice", 4, "water", "Less dense", "Ice floats because the frozen structure is less dense than the water around it."),
  ];
}

function mirrorLesson(): LessonScene[] {
  return [
    beat("mirror", 0, "light", "Light comes back", "A mirror does not store your face. It sends the light back."),
    beat("mirror", 1, "light", "A smooth surface", "The backing is smooth enough that incoming light bounces at an even angle."),
    beat("mirror", 2, "light", "Not scattered", "A rough surface would scatter the light. The mirror keeps the angles even."),
    beat("mirror", 3, "light", "Into your eyes", "Those bounced rays enter your eyes, and you read them as a scene in front of you."),
    beat("mirror", 4, "light", "Redirected light", "The reflection is redirected light, not a picture stored in the glass."),
  ];
}

function stormLesson(): LessonScene[] {
  return [
    beat("storm", 0, "light", "Flash and rumble", "The flash and the rumble leave together, but they do not arrive together."),
    beat("storm", 1, "light", "Light is faster", "Light crosses the air far faster than sound does, so you see the lightning first."),
    beat("storm", 2, "sound", "Sound follows", "The thunder is the sound of that same discharge."),
    beat("storm", 3, "sound", "It arrives later", "The sound reaches you after the flash."),
    beat("storm", 4, "sound", "One event", "A longer wait means the storm is farther away. The flash and the rumble are one event."),
  ];
}

function breathLesson(): LessonScene[] {
  return [
    beat("breath", 0, "body", "A small cloud", "The little cloud in front of your face on a cold day is water, not smoke."),
    beat("breath", 1, "body", "Warm breath", "The air you breathe out is warm and carries invisible water vapor."),
    beat("breath", 2, "water", "Cold air", "Cold air cools that vapor."),
    beat("breath", 3, "water", "Tiny drops", "Some of the vapor becomes tiny liquid droplets."),
    beat("breath", 4, "water", "They scatter light", "Those droplets scatter light, so your breath becomes visible."),
  ];
}
